package org.silvae.domain.care

import android.content.Context
import dagger.hilt.android.qualifiers.ApplicationContext
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.Json
import javax.inject.Inject
import javax.inject.Singleton

/**
 * The 400-species care catalog, bundled as JSON assets (mirrors
 * apps/web/src/lib/seed.ts bundling the same data/species JSON files at
 * build time). Parsed once and cached in memory — small enough (~1.8 MB raw)
 * that there's no need for a database table.
 */
@Singleton
class SpeciesCatalog @Inject constructor(@ApplicationContext private val context: Context) {
    private val json = Json { ignoreUnknownKeys = true }
    private var cache: List<Species>? = null

    suspend fun all(): List<Species> = withContext(Dispatchers.IO) {
        cache ?: load().also { cache = it }
    }

    suspend fun bySlug(slug: String): Species? = all().find { it.slug == slug } ?: customSpecies(slug)

    /**
     * Custom plants added on the web use a `custom-w<water>-f<feed>-<g|s|h>-<encoded name>` slug.
     * Older custom slugs without the schedule still work with 7-day watering and 14-day feeding.
     */
    private fun customSpecies(slug: String): Species? {
        if (!slug.startsWith("custom-")) return null
        var namePart = slug.removePrefix("custom-")
        var waterDays = 7.0
        var feedDays = 14.0
        var npk = Npk(3.0, 1.0, 2.0)
        val match = Regex("""^custom-w(\d{1,2})-f(\d{1,3})-([gsh])-(.+)$""").matchEntire(slug)
        if (match != null) {
            waterDays = match.groupValues[1].toDoubleOrNull()?.coerceIn(1.0, 60.0) ?: 7.0
            feedDays = match.groupValues[2].toDoubleOrNull()?.coerceIn(1.0, 120.0) ?: 14.0
            npk = when (match.groupValues[3]) {
                "s" -> Npk(6.0, 3.0, 3.0)
                "h" -> Npk(10.0, 6.0, 4.0)
                else -> Npk(3.0, 1.0, 2.0)
            }
            namePart = match.groupValues[4]
        }
        val name = runCatching { java.net.URLDecoder.decode(namePart, "UTF-8") }.getOrNull()?.trim()?.takeIf { it.isNotEmpty() } ?: return null
        return Species(
            slug = slug,
            commonNames = listOf(name),
            scientificName = "Custom plant",
            family = "Custom",
            toxicity = SpeciesToxicity(pets = false),
            ideal = SpeciesIdeal(
                luxMin = 500.0, luxIdeal = 2500.0, luxMax = 20000.0,
                tempMinC = 15.0, tempMaxC = 30.0,
                humidityMin = 40.0, humidityMax = 70.0,
                phMin = 5.5, phMax = 7.0,
                npk = npk,
                waterIntervalDays = waterDays, waterAmountMl = 500.0,
                fertIntervalDays = feedDays, mistIntervalDays = 7.0,
                repotIntervalMonths = 18.0, rotateIntervalDays = 30.0,
            ),
            tolerance = SpeciesTolerance(drought = "MED", shade = "MED", cold = "LOW"),
            growth = SpeciesGrowth(rate = "MEDIUM", maxHeightCm = 100.0),
        )
    }

    suspend fun search(query: String, limit: Int = 30): List<Species> {
        val q = query.trim().lowercase()
        val list = all()
        if (q.isEmpty()) return list.take(limit)
        return list.filter { s ->
            s.scientificName.lowercase().contains(q) || s.commonNames.any { it.lowercase().contains(q) }
        }.take(limit)
    }

    private fun load(): List<Species> {
        val names = context.assets.list("species") ?: emptyArray()
        return names.mapNotNull { name ->
            runCatching {
                context.assets.open("species/$name").bufferedReader().use { json.decodeFromString<Species>(it.readText()) }
            }.getOrNull()
        }.sortedBy { it.commonNames.firstOrNull() ?: it.scientificName }
    }
}
