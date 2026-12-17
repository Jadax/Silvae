package org.silvae.domain.care

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

/** Mirrors the catalog-matching cases in apps/web/src/lib/identify.test.ts. */
class SpeciesMatchTest {
    private fun species(slug: String, scientificName: String) = Species(
        slug = slug,
        commonNames = listOf(slug),
        scientificName = scientificName,
        family = "Testaceae",
        toxicity = SpeciesToxicity(pets = false),
        ideal = SpeciesIdeal(
            luxMin = 500.0, luxIdeal = 1200.0, luxMax = 12000.0,
            tempMinC = 15.0, tempMaxC = 30.0, humidityMin = 40.0, humidityMax = 70.0,
            phMin = 6.0, phMax = 7.5, npk = Npk(2.0, 1.0, 2.0),
            waterIntervalDays = 10.0, waterAmountMl = 300.0,
            fertIntervalDays = 21.0, mistIntervalDays = 10.0,
            repotIntervalMonths = 24.0, rotateIntervalDays = 30.0,
        ),
        tolerance = SpeciesTolerance(drought = "MED", shade = "MED", cold = "LOW"),
        growth = SpeciesGrowth(rate = "MEDIUM", maxHeightCm = 100.0),
    )

    private val catalog = listOf(
        species("monstera-deliciosa", "Monstera deliciosa"),
        species("epipremnum-aureum", "Epipremnum aureum"),
        species("dracaena-trifasciata", "Dracaena trifasciata"),
        species("alocasia-amazonica", "Alocasia × amazonica"),
        species("calathea-orbifolia", "Calathea orbifolia"),
        species("ficus-lyrata", "Ficus lyrata"),
        species("philodendron-micans", "Philodendron hederaceum 'Micans'"),
    )

    @Test
    fun `exact match ignores case and extra whitespace`() {
        assertEquals("monstera-deliciosa", SpeciesMatcher.match("  monstera   DELICIOSA ", catalog)?.slug)
    }

    @Test
    fun `cultivar suffix is stripped before matching`() {
        assertEquals("ficus-lyrata", SpeciesMatcher.match("Ficus lyrata 'Bambino'", catalog)?.slug)
        assertEquals("ficus-lyrata", SpeciesMatcher.match("Ficus lyrata cv. Bambino", catalog)?.slug)
    }

    @Test
    fun `superseded names resolve through aliases`() {
        assertEquals("dracaena-trifasciata", SpeciesMatcher.match("Sansevieria trifasciata", catalog)?.slug)
        assertEquals("epipremnum-aureum", SpeciesMatcher.match("Scindapsus aureus", catalog)?.slug)
        assertEquals("alocasia-amazonica", SpeciesMatcher.match("Alocasia amazonica", catalog)?.slug)
        assertEquals("alocasia-amazonica", SpeciesMatcher.match("Alocasia x amazonica", catalog)?.slug)
    }

    @Test
    fun `calathea and goeppertia are treated as the same genus`() {
        assertEquals("calathea-orbifolia", SpeciesMatcher.match("Goeppertia orbifolia", catalog)?.slug)
    }

    @Test
    fun `unknown species returns null and matchAll drops duplicates`() {
        assertNull(SpeciesMatcher.match("Unknownus plantus", catalog))
        val matches = SpeciesMatcher.matchAll(
            listOf("Monstera deliciosa", "Sansevieria trifasciata", "Monstera deliciosa", "Nope nope"),
            catalog,
        )
        assertEquals(listOf("monstera-deliciosa", "dracaena-trifasciata"), matches.map { it.slug })
    }
}
