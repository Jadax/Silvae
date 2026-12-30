import { describe, expect, it } from "vitest";
import { customSpeciesSlug, speciesBySlug } from "./seed";

describe("custom plants", () => {
  it("builds a generic care guide for a plant that is not in the library", () => {
    const slug = customSpeciesSlug("  Variegated mystery plant  ");
    const species = speciesBySlug(slug);
    expect(species?.commonNames[0]).toBe("Variegated mystery plant");
    expect(species?.scientificName).toBe("Custom plant");
    expect(species?.ideal.waterIntervalDays).toBe(7);
    expect(species?.growth.rate).toBe("MEDIUM");
  });

  it("keeps built-in species lookup unchanged", () => {
    expect(speciesBySlug("monstera-deliciosa")?.commonNames.length).toBeGreaterThan(0);
    expect(speciesBySlug("not-a-custom-slug")).toBeUndefined();
  });
});
