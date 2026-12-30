package org.silvae.domain.billing

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** Mirrors the server-side entitlement rules in server/functions/lib/quota.ts. */
class PlusRulesTest {
    private val now = 1_797_788_000_000L // 2026-12-20-ish

    @Test
    fun `no entitlement means not active`() {
        assertFalse(PlusRules.cachedEntitlementActive(false, null, now))
        assertFalse(PlusRules.cachedEntitlementActive(false, "2099-01-01T00:00:00Z", now))
    }

    @Test
    fun `lifetime entitlement stays active without an expiry`() {
        assertTrue(PlusRules.cachedEntitlementActive(true, null, now))
        assertTrue(PlusRules.cachedEntitlementActive(true, "", now))
    }

    @Test
    fun `subscription is active until expiry and inactive after`() {
        assertTrue(PlusRules.cachedEntitlementActive(true, "2027-01-20T00:00:00Z", now))
        assertFalse(PlusRules.cachedEntitlementActive(true, "2026-12-01T00:00:00Z", now))
    }

    @Test
    fun `a corrupt expiry fails closed`() {
        assertFalse(PlusRules.cachedEntitlementActive(true, "not-a-date", now))
    }

    @Test
    fun `quota message names the limit and where to upgrade`() {
        val msg = PlusRules.quotaExceededMessage(5)
        assertTrue(msg.contains("5 free photo IDs"))
        assertTrue(msg.contains("Silvae Plus"))
    }
}
