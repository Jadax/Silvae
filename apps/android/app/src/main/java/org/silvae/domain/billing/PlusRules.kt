package org.silvae.domain.billing

import java.time.Instant

/**
 * Small pure rules behind the cached Silvae Plus entitlement. Kept separate
 * from the billing client so they can be unit tested on the JVM.
 */
object PlusRules {
    /** True when a locally cached entitlement should still unlock Plus. */
    fun cachedEntitlementActive(plus: Boolean, expiresAtIso: String?, nowMillis: Long): Boolean {
        if (!plus) return false
        if (expiresAtIso.isNullOrBlank()) return true // lifetime or not yet synced; server re-checks
        val expiry = runCatching { Instant.parse(expiresAtIso).toEpochMilli() }.getOrNull() ?: return false
        return expiry > nowMillis
    }

    /** Copy for the free monthly photo-ID limit (shared by Android error handling). */
    fun quotaExceededMessage(limit: Int): String =
        "You've used your $limit free photo IDs this month. Silvae Plus gives you unlimited IDs: open You, then Silvae Plus."
}
