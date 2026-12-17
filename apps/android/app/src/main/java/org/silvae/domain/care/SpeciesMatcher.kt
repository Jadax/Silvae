package org.silvae.domain.care

/**
 * Maps identification-service scientific names onto the bundled catalog.
 * A direct port of findHit/normalizeName/SPECIES_ALIASES from
 * apps/web/src/lib/identify.ts: exact match, then cultivar/rank-stripped
 * match, then known synonyms (Sansevieria -> Dracaena, Scindapsus aureus ->
 * Epipremnum aureum, ...), then the Calathea/Goeppertia reclassification.
 */
object SpeciesMatcher {
    private val aliases: Map<String, String> = mapOf(
        "aloe barbadensis" to "Aloe vera",
        "scindapsus aureus" to "Epipremnum aureum",
        "pothos aureus" to "Epipremnum aureum",
        "rhaphidophora aurea" to "Epipremnum aureum",
        "sansevieria trifasciata" to "Dracaena trifasciata",
        "sansevieria laurentii" to "Dracaena trifasciata",
        "sansevieria zeylanica" to "Dracaena trifasciata",
        "sansevieria cylindrica" to "Dracaena angolensis",
        "nephthytis podophyllum" to "Syngonium podophyllum",
        "monstera friedrichsthalii" to "Monstera adansonii",
        "philodendron oxycardium" to "Philodendron hederaceum",
        "philodendron scandens" to "Philodendron hederaceum",
        "philodendron micans" to "Philodendron hederaceum 'Micans'",
        "chlorophytum elatum" to "Chlorophytum comosum",
        "ficus pandurata" to "Ficus lyrata",
        "dracaena deremensis" to "Dracaena fragrans",
        "dracaena compacta" to "Dracaena fragrans",
        "crassula argentea" to "Crassula ovata",
        "alocasia x amazonica" to "Alocasia × amazonica",
        "alocasia amazonica" to "Alocasia × amazonica",
        "tillandsia cyanea" to "Wallisia cyanea",
        "hedera canariensis" to "Hedera helix",
        "peperomia obtusifolia variegata" to "Peperomia obtusifolia",
    )

    /** Lower-case, treat ×/x as the same hybrid mark, drop apostrophes, collapse whitespace. */
    fun normalize(name: String): String = name
        .lowercase()
        .replace('×', 'x')
        .replace("'", "")
        .replace("`", "")
        .replace("’", "")
        .replace(Regex("\\s+"), " ")
        .trim()

    /** Strip trailing cultivar and rank bits: "Ficus lyrata cv. Bambino" -> "Ficus lyrata". */
    fun baseName(name: String): String = name
        .replace(Regex("\\s+['’][^'’]*['’]\\s*$"), "")
        .replace(Regex("\\s+cv\\.?\\s+.+$", RegexOption.IGNORE_CASE), "")
        .replace(Regex("\\s+(var\\.?|subsp\\.?|ssp\\.?|f\\.|subf\\.?)\\s+.*$", RegexOption.IGNORE_CASE), "")
        .trim()

    private fun swappedGoeppertia(base: String): String? = when {
        base.startsWith("calathea ") -> "goeppertia " + base.removePrefix("calathea ")
        base.startsWith("goeppertia ") -> "calathea " + base.removePrefix("goeppertia ")
        else -> null
    }

    /** Best catalog match for one scientific name, or null when the catalog has no care guide. */
    fun match(scientificName: String, catalog: List<Species>): Species? {
        val full = normalize(scientificName)
        if (full.isEmpty()) return null
        val base = normalize(baseName(scientificName))

        catalog.firstOrNull { normalize(it.scientificName) == full }?.let { return it }
        catalog.firstOrNull { normalize(it.scientificName) == base }?.let { return it }

        val alias = aliases[full] ?: aliases[base]
        if (alias != null) {
            val target = normalize(alias)
            catalog.firstOrNull { normalize(it.scientificName) == target }?.let { return it }
        }

        swappedGoeppertia(base)?.let { target ->
            catalog.firstOrNull { normalize(it.scientificName) == target }?.let { return it }
        }
        return null
    }

    /** Match a ranked suggestion list, keeping order and dropping duplicates. */
    fun matchAll(scientificNames: List<String>, catalog: List<Species>): List<Species> =
        scientificNames.mapNotNull { match(it, catalog) }.distinctBy { it.slug }
}
