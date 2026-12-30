package org.silvae.domain.care

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.Instant
import java.time.temporal.ChronoUnit

/** "Still moist" is a check, not a watering: it logs separately and asks again tomorrow. */
class MoistCheckTest {
    private val now = Instant.parse("2026-12-30T10:00:00Z")

    @Test
    fun `still moist adds one day to a due plant or a later planned date`() {
        // Due today: check again tomorrow.
        assertEquals("2026-12-31T10:00:00Z", stillMoistNextAt(now.minus(2, ChronoUnit.HOURS), now).toString())
        assertEquals("2026-12-31T10:00:00Z", stillMoistNextAt(null, now).toString())
        // Planned for 1 January: one more day means 2 January, never earlier.
        val planned = Instant.parse("2027-01-01T08:00:00Z")
        assertEquals("2027-01-02T08:00:00Z", stillMoistNextAt(planned, now).toString())
        // Overdue: check again tomorrow.
        assertEquals("2026-12-31T10:00:00Z", stillMoistNextAt(now.minus(5, ChronoUnit.DAYS), now).toString())
    }

    @Test
    fun `today's care note tells watered and checked apart`() {
        assertEquals("Watered today", todayCareNote("water", now.toString(), "plastic", now))
        assertEquals("Refreshed today", todayCareNote("water", now.toString(), "glass", now))
        assertEquals("Checked today, still damp", todayCareNote(MOIST_CHECK, now.toString(), "terracotta", now))
        assertNull(todayCareNote("water", now.minus(2, ChronoUnit.DAYS).toString(), "plastic", now))
        assertNull(todayCareNote("mist", now.toString(), "plastic", now))
    }

    @Test
    fun `history label reads naturally for a moist check`() {
        assertEquals("Checked, still damp", careEventLabel(MOIST_CHECK))
        assertEquals("Water", careEventLabel("water"))
    }

    @Test
    fun `a moist check makes the next reminder say check soil`() {
        assertEquals(true, isCheckNext(waterAt = now.minus(1, ChronoUnit.HOURS), checkAt = now))
        assertEquals(false, isCheckNext(waterAt = now, checkAt = now.minus(1, ChronoUnit.HOURS)))
        val tomorrow = Instant.now().plus(1, ChronoUnit.DAYS)
        assertEquals("Check soil tomorrow", waterStatusLabel(tomorrow, "Water", check = true).label)
        assertEquals("Water tomorrow", waterStatusLabel(tomorrow, "Water", check = false).label)
    }

    @Test
    fun `two pots of the same plant get different intervals`() {
        val species = Species(
            slug = "monstera-deliciosa",
            commonNames = listOf("Swiss cheese plant"),
            scientificName = "Monstera deliciosa",
            family = "Araceae",
            toxicity = SpeciesToxicity(pets = true),
            ideal = SpeciesIdeal(
                luxMin = 1500.0, luxIdeal = 2500.0, luxMax = 20000.0,
                tempMinC = 18.0, tempMaxC = 30.0, humidityMin = 50.0, humidityMax = 80.0,
                phMin = 5.5, phMax = 7.0, npk = Npk(3.0, 1.0, 2.0),
                waterIntervalDays = 7.0, waterAmountMl = 500.0,
                fertIntervalDays = 14.0, mistIntervalDays = 7.0,
                repotIntervalMonths = 18.0, rotateIntervalDays = 30.0,
            ),
            tolerance = SpeciesTolerance(drought = "LOW", shade = "MED", cold = "LOW"),
            growth = SpeciesGrowth(rate = "FAST", maxHeightCm = 300.0),
        )
        val env = Env(tempC = 22.0, rh = 55.0, uvIndex = 2.0, season = "spring")
        val terracotta = nextWaterAt(species, "terracotta", 20.0, "standard", "indoor", env, now)
        val plastic = nextWaterAt(species, "plastic", 20.0, "standard", "indoor", env, now)
        assertTrue("terracotta should dry faster than plastic", terracotta.intervalDays < plastic.intervalDays)
        assertTrue(terracotta.modifiers.any { it.name == "terracottaPot" })
    }
}
