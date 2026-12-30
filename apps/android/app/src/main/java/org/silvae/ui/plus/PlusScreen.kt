package org.silvae.ui.plus

import android.app.Activity
import android.content.ActivityNotFoundException
import android.content.Context
import android.content.ContextWrapper
import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import org.silvae.data.billing.PlusOffer
import org.silvae.data.billing.PlusState
import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import java.time.format.FormatStyle

private const val SUBSCRIPTIONS_URL = "https://play.google.com/store/account/subscriptions?sku=silvae_plus&package=org.silvae"

@Composable
fun PlusScreen(
    padding: PaddingValues,
    onBack: () -> Unit,
    viewModel: PlusViewModel = hiltViewModel(),
) {
    val state by viewModel.state.collectAsState()
    val context = LocalContext.current
    LaunchedEffect(Unit) { viewModel.open() }

    PlusContent(
        state = state,
        modifier = Modifier.fillMaxSize().padding(padding),
        onBack = onBack,
        onOpenUrl = { url -> openUrl(context, url) },
        onBuy = { option -> context.findActivity()?.let { viewModel.buy(it, option) } },
        onRestore = viewModel::restore,
        onClearMessage = viewModel::clearMessage,
    )
}

@Composable
internal fun PlusContent(
    state: PlusState,
    onBack: () -> Unit,
    onOpenUrl: (String) -> Unit,
    onBuy: (String) -> Unit,
    onRestore: () -> Unit,
    onClearMessage: () -> Unit,
    modifier: Modifier = Modifier,
) {
    Column(
        modifier = modifier.padding(horizontal = 18.dp).verticalScroll(rememberScrollState()).imePadding(),
    ) {
        TextButton(onClick = onBack) { Text("← Back") }
        Text("Silvae Plus", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.ExtraBold)
        Text(
            if (state.plus) "You're a Silvae Plus supporter. Thank you."
            else "Unlimited plant photo IDs. Still no ads, no data selling.",
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            modifier = Modifier.padding(top = 4.dp, bottom = 14.dp),
        )

        if (state.plus) {
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(22.dp),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.primaryContainer),
            ) {
                Column(Modifier.padding(18.dp)) {
                    Text("Silvae Plus is active", fontWeight = FontWeight.Bold, fontSize = 17.sp)
                    Text(
                        state.expiresAt?.let { "Current period ends around ${formatPlusDate(it)}. Renews or ends through Google Play." }
                            ?: "Lifetime supporter. Every photo ID is unlimited.",
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.padding(top = 4.dp),
                    )
                }
            }
            OutlinedButton(
                onClick = { onOpenUrl(SUBSCRIPTIONS_URL) },
                modifier = Modifier.padding(top = 12.dp),
            ) { Text("Manage subscription in Google Play") }
        } else {
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(22.dp),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
            ) {
                Column(Modifier.padding(18.dp)) {
                    Text("What Silvae Plus gives you", fontWeight = FontWeight.Bold)
                    Benefit("💬", "Unlimited photo IDs in Add Plant and Plant Doctor")
                    Benefit("🩺", "Unlimited photo health checks on your journal photos")
                    Benefit("☁️", "Works on your phone and the web with the same account")
                    Benefit("🌱", "Every care feature stays free: watering and feeding plans, care history, growth journal, 400-species library and the symptom checklist")
                    Benefit("🚫", "No ads. No data selling. Ever.")
                    Text(
                        "Free accounts get 5 photo IDs a month. Opening a photo from cache is always free.",
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        fontSize = 12.sp,
                        modifier = Modifier.padding(top = 10.dp),
                    )
                }
            }
        }

        state.message?.let { message ->
            Card(
                modifier = Modifier.fillMaxWidth().padding(top = 12.dp),
                shape = RoundedCornerShape(18.dp),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.errorContainer),
            ) {
                Column(Modifier.padding(14.dp)) {
                    Text(message)
                    TextButton(onClick = onClearMessage) { Text("Dismiss") }
                }
            }
        }

        if (!state.plus) {
            Text(
                "Choose your plan",
                fontWeight = FontWeight.Bold,
                style = MaterialTheme.typography.titleMedium,
                modifier = Modifier.padding(top = 18.dp),
            )
            if (state.loadingOffers && state.yearly == null && state.monthly == null && state.lifetime == null) {
                Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.padding(top = 12.dp)) {
                    CircularProgressIndicator(Modifier.width(20.dp).height(20.dp), strokeWidth = 2.dp)
                    Spacer(Modifier.width(10.dp))
                    Text("Loading prices from Google Play…", color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
            state.yearly?.let { offer ->
                OfferCard(
                    offer = offer,
                    title = "Yearly",
                    badge = "Best value",
                    period = "per year",
                    highlighted = true,
                    enabled = !state.busy,
                    busy = state.busy,
                    onClick = { onBuy("yearly") },
                )
            }
            state.monthly?.let { offer ->
                OfferCard(
                    offer = offer,
                    title = "Monthly",
                    badge = null,
                    period = "per month",
                    highlighted = false,
                    enabled = !state.busy,
                    busy = state.busy,
                    onClick = { onBuy("monthly") },
                )
            }
            state.lifetime?.let { offer ->
                OfferCard(
                    offer = offer,
                    title = "Lifetime",
                    badge = "One-time",
                    period = "once, yours forever",
                    highlighted = false,
                    enabled = !state.busy,
                    busy = state.busy,
                    onClick = { onBuy("lifetime") },
                )
            }
            if (state.yearly != null || state.monthly != null || state.lifetime != null) {
                TextButton(onClick = onRestore, modifier = Modifier.padding(top = 6.dp)) {
                    Text("Restore purchases")
                }
            } else if (!state.loadingOffers) {
                OutlinedButton(onClick = onRestore, modifier = Modifier.padding(top = 12.dp)) {
                    Text("Retry / Restore purchases")
                }
            }
            if (state.busy) {
                Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.padding(top = 8.dp)) {
                    CircularProgressIndicator(Modifier.width(18.dp).height(18.dp), strokeWidth = 2.dp)
                    Spacer(Modifier.width(10.dp))
                    Text("Confirming with Google Play…", color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
            Text(
                "Payment goes through Google Play. Subscriptions renew automatically unless cancelled at least 24 hours before the period ends. Manage or cancel anytime in Google Play > Subscriptions. Prices are set by Google Play for your country.",
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                fontSize = 12.sp,
                modifier = Modifier.padding(top = 16.dp, bottom = 24.dp),
            )
        }
    }
}

@Composable
private fun Benefit(icon: String, text: String) {
    Row(modifier = Modifier.fillMaxWidth().padding(top = 10.dp)) {
        Text(icon, fontSize = 18.sp)
        Spacer(Modifier.width(10.dp))
        Text(text, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

@Composable
private fun OfferCard(
    offer: PlusOffer,
    title: String,
    badge: String?,
    period: String,
    highlighted: Boolean,
    enabled: Boolean,
    busy: Boolean,
    onClick: () -> Unit,
) {
    Card(
        modifier = Modifier.fillMaxWidth().padding(top = 10.dp),
        shape = RoundedCornerShape(20.dp),
        colors = CardDefaults.cardColors(
            containerColor = if (highlighted) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surface,
        ),
    ) {
        Row(
            modifier = Modifier.fillMaxWidth().padding(16.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween,
        ) {
            Column(Modifier.weight(1f).padding(end = 8.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(title, fontWeight = FontWeight.Bold)
                    badge?.let {
                        Spacer(Modifier.width(8.dp))
                        Text(
                            it,
                            fontSize = 10.sp,
                            fontWeight = FontWeight.ExtraBold,
                            color = MaterialTheme.colorScheme.primary,
                        )
                    }
                }
                Text("${offer.price} $period", color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            Button(
                onClick = onClick,
                enabled = enabled,
                colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.secondary),
            ) { Text(if (busy) "…" else "Choose") }
        }
    }
}

private tailrec fun Context.findActivity(): Activity? = when (this) {
    is Activity -> this
    is ContextWrapper -> baseContext.findActivity()
    else -> null
}

private fun openUrl(context: Context, url: String) {
    try {
        context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
    } catch (_: ActivityNotFoundException) {
        // No browser on the device; the Play Store app handles subscriptions anyway.
    }
}

private fun formatPlusDate(iso: String): String {
    val formatter = DateTimeFormatter.ofLocalizedDate(FormatStyle.MEDIUM)
    return runCatching { Instant.parse(iso).atZone(ZoneId.systemDefault()).toLocalDate().format(formatter) }
        .getOrDefault(iso.take(10))
}
