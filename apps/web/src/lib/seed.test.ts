import { describe, expect, it } from "vitest";
import { customSpeciesSlug, parseCustomSpeciesSlug, speciesBySlug } from "./seed";

describe("custom plants", () => {
  it("builds a generic care guide for a plant that is not in the library", () => {
    const slug = customSpeciesSlug("  Variegated mystery plant  ");
    const species = speciesBySlug(slug);
    expect(species?.commonNames[0]).toBe("Variegated mystery plant");
    expect(species?.scientificName).toBe("Custom plant");
    expect(species?.ideal.waterIntervalDays).toBe(7);
    expect(species?.ideal.fertIntervalDays).toBe(14);
    expect(species?.growth.rate).toBe("MEDIUM");
  });

  it("keeps the person's own watering and feeding days and feed strength", () => {
    const slug = customSpeciesSlug("Desert cactus", { waterDays: 21, feedDays: 45, feedStrength: "standard" });
    expect(parseCustomSpeciesSlug(slug)).toEqual({
      name: "Desert cactus",
      options: { waterDays: 21, feedDays: 45, feedStrength: "standard" },
    });
    const species = speciesBySlug(slug);
    expect(species?.commonNames[0]).toBe("Desert cactus");
    expect(species?.ideal.waterIntervalDays).toBe(21);
    expect(species?.ideal.fertIntervalDays).toBe(45);
    expect(species?.ideal.npk).toEqual({ n: 6, p: 3, k: 3 });
    expect(speciesBySlug(customSpeciesSlug("Heavy feeder", { feedStrength: "hungry" }))?.ideal.npk).toEqual({ n: 10, p: 6, k: 4 });
  });

  it("clamps silly numbers and still reads older custom plant slugs", () => {
    const clamped = parseCustomSpeciesSlug(customSpeciesSlug("Big drinker", { waterDays: 500, feedDays: 0 }));
    expect(clamped?.options.waterDays).toBe(60);
    expect(clamped?.options.feedDays).toBe(1);
    const legacy = speciesBySlug(`custom-${encodeURIComponent("My old fern")}`);
    expect(legacy?.commonNames[0]).toBe("My old fern");
    expect(legacy?.ideal.waterIntervalDays).toBe(7);
    expect(legacy?.ideal.fertIntervalDays).toBe(14);
  });

  it("keeps built-in species lookup unchanged", () => {
    expect(speciesBySlug("monstera-deliciosa")?.commonNames.length).toBeGreaterThan(0);
    expect(speciesBySlug("not-a-custom-slug")).toBeUndefined();
  });
});

