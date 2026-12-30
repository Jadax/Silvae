import { SpeciesSchema, type Species } from "@silvae/core";

/**
 * Offline species catalog. Single source of truth is `data/species/*.json`
 * (schema-validated by `pnpm data:validate`); this glob bundles those files
 * into the app so the offline catalog can never drift from the seeds.
 * Production additionally reads the public Firestore collection `species/{slug}` (C-7).
 */
const RAW_SPECIES: Record<string, unknown> = import.meta.glob(
  "../../../../data/species/*.json",
  { eager: true, import: "default" },
);

export const SPECIES: Species[] = Object.values(RAW_SPECIES)
  .map((raw) => SpeciesSchema.parse(raw))
  .sort((a, b) => a.slug.localeCompare(b.slug));

const CUSTOM_PREFIX = "custom-";

/** Turn a plant name someone typed into a custom species slug. */
export function customSpeciesSlug(name: string): string {
  const trimmed = name.trim().replace(/\s+/g, " ").slice(0, 60);
  return `${CUSTOM_PREFIX}${encodeURIComponent(trimmed)}`;
}

/** A plain houseplant fallback for plants that are not in the built-in 400 species library. */
function customSpecies(slug: string): Species | undefined {
  if (!slug.startsWith(CUSTOM_PREFIX)) return undefined;
  let name = slug.slice(CUSTOM_PREFIX.length);
  try {
    name = decodeURIComponent(name);
  } catch {
    // keep the raw text if the slug is malformed
  }
  const clean = name.trim();
  if (!clean) return undefined;
  return {
    slug,
    commonNames: [clean],
    scientificName: "Custom plant",
    family: "Custom",
    toxicity: { pets: false },
    ideal: {
      luxMin: 500, luxIdeal: 2500, luxMax: 20000,
      tempMinC: 15, tempMaxC: 30,
      humidityMin: 40, humidityMax: 70,
      phMin: 5.5, phMax: 7,
      npk: { n: 3, p: 1, k: 2 },
      waterIntervalDays: 7, waterAmountMl: 500,
      fertIntervalDays: 14, mistIntervalDays: 7,
      repotIntervalMonths: 18, rotateIntervalDays: 30,
    },
    tolerance: { drought: "MED", shade: "MED", cold: "LOW" },
    growth: { rate: "MEDIUM", maxHeightCm: 100 },
  };
}

export function speciesBySlug(slug: string): Species | undefined {
  return SPECIES.find((s) => s.slug === slug) ?? customSpecies(slug);
}
