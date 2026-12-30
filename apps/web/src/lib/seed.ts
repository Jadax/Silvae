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

export type CustomFeedStrength = "gentle" | "standard" | "hungry";

export interface CustomPlantOptions {
  waterDays: number;
  feedDays: number;
  feedStrength: CustomFeedStrength;
}

export const DEFAULT_CUSTOM_OPTIONS: CustomPlantOptions = { waterDays: 7, feedDays: 14, feedStrength: "gentle" };

const CUSTOM_FEED_CODE: Record<CustomFeedStrength, string> = { gentle: "g", standard: "s", hungry: "h" };
const CUSTOM_CODE_FEED: Record<string, CustomFeedStrength> = { g: "gentle", s: "standard", h: "hungry" };
// feedingStrength() reads NPK totals: under 8 gentle, 8 to 19 standard, 20 or more hungry.
const CUSTOM_NPK: Record<CustomFeedStrength, { n: number; p: number; k: number }> = {
  gentle: { n: 3, p: 1, k: 2 },
  standard: { n: 6, p: 3, k: 3 },
  hungry: { n: 10, p: 6, k: 4 },
};

function clampCustomInt(value: number | undefined, min: number, max: number, fallback: number): number {
  if (typeof value !== "number" || !Number.isFinite(value)) return fallback;
  return Math.min(max, Math.max(min, Math.round(value)));
}

/** Turn a plant name and the person's base schedule into a custom species slug. */
export function customSpeciesSlug(name: string, options: Partial<CustomPlantOptions> = {}): string {
  const waterDays = clampCustomInt(options.waterDays, 1, 60, DEFAULT_CUSTOM_OPTIONS.waterDays);
  const feedDays = clampCustomInt(options.feedDays, 1, 120, DEFAULT_CUSTOM_OPTIONS.feedDays);
  const strength = options.feedStrength && CUSTOM_FEED_CODE[options.feedStrength] ? options.feedStrength : DEFAULT_CUSTOM_OPTIONS.feedStrength;
  const trimmed = name.trim().replace(/\s+/g, " ").slice(0, 60);
  return `${CUSTOM_PREFIX}w${waterDays}-f${feedDays}-${CUSTOM_FEED_CODE[strength]}-${encodeURIComponent(trimmed)}`;
}

export function parseCustomSpeciesSlug(slug: string): { name: string; options: CustomPlantOptions } | undefined {
  if (!slug.startsWith(CUSTOM_PREFIX)) return undefined;
  let namePart = slug.slice(CUSTOM_PREFIX.length);
  const options: CustomPlantOptions = { ...DEFAULT_CUSTOM_OPTIONS };
  const match = slug.match(/^custom-w(\d{1,2})-f(\d{1,3})-([gsh])-(.+)$/);
  if (match) {
    options.waterDays = clampCustomInt(Number(match[1]), 1, 60, DEFAULT_CUSTOM_OPTIONS.waterDays);
    options.feedDays = clampCustomInt(Number(match[2]), 1, 120, DEFAULT_CUSTOM_OPTIONS.feedDays);
    options.feedStrength = CUSTOM_CODE_FEED[match[3]] ?? DEFAULT_CUSTOM_OPTIONS.feedStrength;
    namePart = match[4];
  }
  let name = namePart;
  try {
    name = decodeURIComponent(namePart);
  } catch {
    // keep the raw text if the slug is malformed
  }
  const clean = name.trim();
  if (!clean) return undefined;
  return { name: clean, options };
}

/** A houseplant profile for plants that are not in the built-in 400 species library. */
function customSpecies(slug: string): Species | undefined {
  const parsed = parseCustomSpeciesSlug(slug);
  if (!parsed) return undefined;
  const { name, options } = parsed;
  return {
    slug,
    commonNames: [name],
    scientificName: "Custom plant",
    family: "Custom",
    toxicity: { pets: false },
    ideal: {
      luxMin: 500, luxIdeal: 2500, luxMax: 20000,
      tempMinC: 15, tempMaxC: 30,
      humidityMin: 40, humidityMax: 70,
      phMin: 5.5, phMax: 7,
      npk: CUSTOM_NPK[options.feedStrength],
      waterIntervalDays: options.waterDays,
      waterAmountMl: 500,
      fertIntervalDays: options.feedDays,
      mistIntervalDays: 7,
      repotIntervalMonths: 18,
      rotateIntervalDays: 30,
    },
    tolerance: { drought: "MED", shade: "MED", cold: "LOW" },
    growth: { rate: "MEDIUM", maxHeightCm: 100 },
  };
}

export function speciesBySlug(slug: string): Species | undefined {
  return SPECIES.find((s) => s.slug === slug) ?? customSpecies(slug);
}
