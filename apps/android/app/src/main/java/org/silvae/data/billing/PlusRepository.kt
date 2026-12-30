package org.silvae.data.billing

import android.app.Activity
import android.content.Context
import com.android.billingclient.api.AcknowledgePurchaseParams
import com.android.billingclient.api.BillingClient
import com.android.billingclient.api.BillingClientStateListener
import com.android.billingclient.api.BillingFlowParams
import com.android.billingclient.api.BillingResult
import com.android.billingclient.api.PendingPurchasesParams
import com.android.billingclient.api.ProductDetails
import com.android.billingclient.api.Purchase
import com.android.billingclient.api.PurchasesUpdatedListener
import com.android.billingclient.api.QueryProductDetailsParams
import com.android.billingclient.api.QueryPurchasesParams
import dagger.hilt.android.qualifiers.ApplicationContext
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import org.silvae.BuildConfig
import org.silvae.auth.AuthRepository
import org.silvae.domain.billing.PlusRules
import java.util.concurrent.TimeUnit
import javax.inject.Inject
import javax.inject.Singleton
import kotlin.coroutines.resume

/** A purchasable Silvae Plus option, with the localized Play price. */
data class PlusOffer(
    val basePlanId: String,
    val label: String,
    val price: String,
    val period: String,
    val offerToken: String,
    val productDetails: ProductDetails,
)

data class PlusState(
    val plus: Boolean = false,
    val expiresAt: String? = null,
    val monthly: PlusOffer? = null,
    val yearly: PlusOffer? = null,
    val lifetime: PlusOffer? = null,
    val loadingOffers: Boolean = false,
    val busy: Boolean = false,
    val message: String? = null,
    val storeAvailable: Boolean = true,
)

/**
 * Silvae Plus: wraps Google Play Billing (subscription + lifetime one-time
 * product) and confirms every purchase with the Silvae API before granting
 * the entitlement. The same entitlement lives in Firestore, so signing in on
 * the web app with the same account gets Plus too.
 *
 * Free accounts still get every care feature and 5 photo IDs a month; Plus
 * makes photo IDs unlimited. No ads, ever.
 */
@Singleton
class PlusRepository @Inject constructor(
    @ApplicationContext private val context: Context,
    private val auth: AuthRepository,
) {
    companion object {
        const val SUBSCRIPTION_ID = "silvae_plus"
        const val LIFETIME_ID = "silvae_plus_lifetime"
        const val FREE_MONTHLY_LIMIT = 5
    }

    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)
    private val prefs = context.getSharedPreferences("silvae-plus", Context.MODE_PRIVATE)
    private val http = OkHttpClient.Builder()
        .connectTimeout(15, TimeUnit.SECONDS)
        .readTimeout(20, TimeUnit.SECONDS)
        .build()

    private val _state = MutableStateFlow(PlusState())
    val state: StateFlow<PlusState> = _state

    private var connected = false
    private var connecting = false

    private val billingClient: BillingClient = BillingClient.newBuilder(context)
        .setListener(PurchasesUpdatedListener { result, purchases -> onPurchasesUpdated(result, purchases) })
        .enablePendingPurchases(PendingPurchasesParams.newBuilder().enableOneTimeProducts().build())
        .enableAutoServiceReconnection()
        .build()

    init {
        val storedPlus = prefs.getBoolean("plus", false)
        val expires = prefs.getString("expiresAt", null)
        val stillActive = PlusRules.cachedEntitlementActive(storedPlus, expires, System.currentTimeMillis())
        _state.update { it.copy(plus = stillActive, expiresAt = if (stillActive) expires else null) }

        scope.launch {
            auth.authState().collect { user ->
                if (user == null) {
                    setPlus(false, null)
                } else {
                    connect()
                }
            }
        }
    }

    /** Called when the Plus screen opens: reload purchases and current offers. */
    fun open() {
        if (connected) {
            _state.update { it.copy(message = null) }
            scope.launch { refreshPurchases() }
            loadOffers()
        } else {
            connect()
        }
    }

    /** Retry verifying purchases the user already owns (e.g. after an offline purchase). */
    fun restore() {
        _state.update { it.copy(message = null) }
        if (!connected) {
            connect()
            return
        }
        scope.launch {
            refreshPurchases()
            loadOffers()
        }
    }

    fun clearMessage() = _state.update { it.copy(message = null) }

    private fun connect() {
        if (connected || connecting) return
        connecting = true
        billingClient.startConnection(object : BillingClientStateListener {
            override fun onBillingSetupFinished(billingResult: BillingResult) {
                connecting = false
                if (billingResult.responseCode == BillingClient.BillingResponseCode.OK) {
                    connected = true
                    _state.update { it.copy(storeAvailable = true) }
                    scope.launch {
                        refreshPurchases()
                        loadOffers()
                    }
                } else {
                    _state.update {
                        it.copy(
                            storeAvailable = false,
                            loadingOffers = false,
                            message = "Google Play isn't available on this device, so Silvae Plus can't be bought here. The free app still works.",
                        )
                    }
                }
            }

            override fun onBillingServiceDisconnected() {
                connected = false
            }
        })
    }

    private fun onPurchasesUpdated(result: BillingResult, purchases: List<Purchase>?) {
        when (result.responseCode) {
            BillingClient.BillingResponseCode.OK -> {
                val list = purchases.orEmpty()
                scope.launch {
                    if (list.any { it.purchaseState == Purchase.PurchaseState.PENDING }) {
                        _state.update {
                            it.copy(
                                busy = false,
                                message = "Payment is pending. Silvae Plus unlocks as soon as Google Play confirms it.",
                            )
                        }
                    }
                    list.filter { it.purchaseState == Purchase.PurchaseState.PURCHASED }
                        .forEach { verifyAndGrant(it) }
                    _state.update { it.copy(busy = false) }
                }
            }
            BillingClient.BillingResponseCode.USER_CANCELED -> _state.update { it.copy(busy = false) }
            BillingClient.BillingResponseCode.ITEM_ALREADY_OWNED -> {
                _state.update { it.copy(busy = false, message = "You already own Silvae Plus.") }
                scope.launch { refreshPurchases() }
            }
            else -> _state.update { it.copy(busy = false, message = billingMessage(result.responseCode)) }
        }
    }

    private suspend fun refreshPurchases() {
        val subs = queryPurchases(BillingClient.ProductType.SUBS)
        val inapps = queryPurchases(BillingClient.ProductType.INAPP)
        if (subs == null && inapps == null) return
        val active = ((subs ?: emptyList()) + (inapps ?: emptyList()))
            .filter { it.purchaseState == Purchase.PurchaseState.PURCHASED }
        if (active.isNotEmpty()) {
            for (purchase in active) verifyAndGrant(purchase)
        } else if (subs != null && inapps != null) {
            // Both queries answered and nothing is owned: subscription expired or refunded.
            setPlus(false, null)
        }
    }

    private suspend fun queryPurchases(productType: String): List<Purchase>? =
        suspendCancellableCoroutine { cont ->
            val params = QueryPurchasesParams.newBuilder().setProductType(productType).build()
            billingClient.queryPurchasesAsync(params) { result, purchases ->
                if (!cont.isActive) return@queryPurchasesAsync
                if (result.responseCode == BillingClient.BillingResponseCode.OK) cont.resume(purchases) else cont.resume(null)
            }
        }

    private suspend fun verifyAndGrant(purchase: Purchase) {
        val productId = purchase.products.firstOrNull() ?: return
        val kind = when (productId) {
            SUBSCRIPTION_ID -> "subscription"
            LIFETIME_ID -> "lifetime"
            else -> return
        }
        val verified = verifyOnServer(kind, productId, purchase.purchaseToken)
        if (verified == null) {
            _state.update { it.copy(message = "Couldn't reach Silvae to confirm your purchase yet. Please try again.") }
            return
        }
        if (!verified.first) {
            _state.update { it.copy(message = "That purchase couldn't be verified. Please try again or contact support.") }
            return
        }
        setPlus(true, verified.second)
        if (!purchase.isAcknowledged) acknowledge(purchase.purchaseToken)
    }

    private fun acknowledge(purchaseToken: String) {
        val params = AcknowledgePurchaseParams.newBuilder().setPurchaseToken(purchaseToken).build()
        billingClient.acknowledgePurchase(params) { _ -> }
    }

    private suspend fun verifyOnServer(
        kind: String,
        productId: String,
        purchaseToken: String,
    ): Pair<Boolean, String?>? = withContext(Dispatchers.IO) {
        try {
            if (BuildConfig.API_BASE.isBlank()) return@withContext null
            val idToken = auth.idToken() ?: return@withContext null
            val body = JSONObject()
                .put("kind", kind)
                .put("productId", productId)
                .put("purchaseToken", purchaseToken)
                .toString()
                .toRequestBody("application/json".toMediaType())
            val request = Request.Builder()
                .url("${BuildConfig.API_BASE}/verify-purchase")
                .post(body)
                .addHeader("Authorization", "Bearer $idToken")
                .build()
            http.newCall(request).execute().use { response ->
                if (!response.isSuccessful) return@withContext null
                val json = JSONObject(response.body?.string().orEmpty())
                val plus = json.optBoolean("plus", false)
                val expires = if (json.isNull("expiresAt")) null else json.optString("expiresAt").takeIf { it.isNotBlank() && it != "null" }
                Pair(plus, expires)
            }
        } catch (_: Exception) {
            null
        }
    }

    fun loadOffers() {
        if (!billingClient.isReady) {
            connect()
            return
        }
        _state.update { it.copy(loadingOffers = true) }
        val products = listOf(
            QueryProductDetailsParams.Product.newBuilder()
                .setProductId(SUBSCRIPTION_ID)
                .setProductType(BillingClient.ProductType.SUBS)
                .build(),
            QueryProductDetailsParams.Product.newBuilder()
                .setProductId(LIFETIME_ID)
                .setProductType(BillingClient.ProductType.INAPP)
                .build(),
        )
        val params = QueryProductDetailsParams.newBuilder().setProductList(products).build()
        billingClient.queryProductDetailsAsync(params) { result, queryResult ->
            if (result.responseCode != BillingClient.BillingResponseCode.OK) {
                _state.update {
                    it.copy(
                        loadingOffers = false,
                        storeAvailable = false,
                        message = "Couldn't load Silvae Plus offers. Check your connection and try again.",
                    )
                }
                return@queryProductDetailsAsync
            }
            var monthly: PlusOffer? = null
            var yearly: PlusOffer? = null
            var lifetime: PlusOffer? = null
            for (details in queryResult.productDetailsList) {
                when (details.productId) {
                    SUBSCRIPTION_ID -> {
                        details.subscriptionOfferDetails?.forEach { offer ->
                            val phase = offer.pricingPhases.pricingPhaseList.lastOrNull()
                            if (phase != null) {
                                val item = PlusOffer(
                                    basePlanId = offer.basePlanId,
                                    label = if (offer.basePlanId == "yearly") "Yearly" else "Monthly",
                                    price = phase.formattedPrice,
                                    period = phase.billingPeriod,
                                    offerToken = offer.offerToken,
                                    productDetails = details,
                                )
                                when (offer.basePlanId) {
                                    "yearly" -> yearly = item
                                    "monthly" -> monthly = item
                                }
                            }
                        }
                    }
                    LIFETIME_ID -> {
                        val offer = details.oneTimePurchaseOfferDetailsList?.firstOrNull()
                        val token = offer?.offerToken
                        if (offer != null && !token.isNullOrBlank()) {
                            lifetime = PlusOffer(
                                basePlanId = "lifetime",
                                label = "Lifetime",
                                price = offer.formattedPrice,
                                period = "one time",
                                offerToken = token,
                                productDetails = details,
                            )
                        }
                    }
                }
            }
            val none = monthly == null && yearly == null && lifetime == null
            _state.update {
                it.copy(
                    monthly = monthly,
                    yearly = yearly,
                    lifetime = lifetime,
                    loadingOffers = false,
                    message = if (none) "Silvae Plus isn't available on Google Play yet. Try again in a moment." else it.message,
                )
            }
        }
    }

    fun buy(activity: Activity, option: String) {
        val offer = when (option) {
            "monthly" -> _state.value.monthly
            "yearly" -> _state.value.yearly
            "lifetime" -> _state.value.lifetime
            else -> null
        }
        if (offer == null) {
            _state.update { it.copy(message = "That option isn't available right now. Tap Retry and try again.") }
            return
        }
        if (!billingClient.isReady) {
            _state.update { it.copy(message = "Google Play isn't ready yet. Try again in a moment.") }
            connect()
            return
        }
        val productParams = BillingFlowParams.ProductDetailsParams.newBuilder()
            .setProductDetails(offer.productDetails)
            .setOfferToken(offer.offerToken)
            .build()
        val flowParams = BillingFlowParams.newBuilder()
            .setProductDetailsParamsList(listOf(productParams))
            .apply { auth.currentUser?.uid?.let { setObfuscatedAccountId(it) } }
            .build()
        _state.update { it.copy(busy = true, message = null) }
        val launch = billingClient.launchBillingFlow(activity, flowParams)
        if (launch.responseCode != BillingClient.BillingResponseCode.OK) {
            _state.update { it.copy(busy = false, message = billingMessage(launch.responseCode)) }
        }
    }

    private fun setPlus(plus: Boolean, expiresAt: String?) {
        prefs.edit().putBoolean("plus", plus).putString("expiresAt", expiresAt).apply()
        _state.update { it.copy(plus = plus, expiresAt = expiresAt) }
    }

    private fun billingMessage(code: Int): String = when (code) {
        BillingClient.BillingResponseCode.BILLING_UNAVAILABLE -> "Google Play billing isn't available on this device."
        BillingClient.BillingResponseCode.SERVICE_DISCONNECTED,
        BillingClient.BillingResponseCode.SERVICE_UNAVAILABLE,
        BillingClient.BillingResponseCode.NETWORK_ERROR -> "Google Play isn't reachable. Check your connection and try again."
        BillingClient.BillingResponseCode.FEATURE_NOT_SUPPORTED -> "This device's Play Store doesn't support Silvae Plus yet."
        BillingClient.BillingResponseCode.ITEM_UNAVAILABLE -> "Silvae Plus isn't available right now. Try again later."
        else -> "Purchase couldn't start (code $code). Please try again."
    }
}
