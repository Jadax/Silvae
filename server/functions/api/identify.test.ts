import { test } from "node:test";
import assert from "node:assert/strict";
import { imageFromDataUrl, normalizePlantId, normalizePlantNet } from "./identify.js";

test("normalizePlantId maps Plant.id suggestions into IdentifyResponse", () => {
  const out = normalizePlantId({
    result: {
      is_plant: { probability: 0.99 },
      classification: {
        suggestions: [
          { name: "Monstera deliciosa", probability: 0.91 },
          { name: "Monstera adansonii", probability: 0.04 },
          { name: "" },
        ],
      },
      disease: { suggestions: [{ name: "Bacterial spot", probability: 0.2 }] },
    },
  });
  assert.deepEqual(out.species, [
    { scientificName: "Monstera deliciosa", confidence: 0.91 },
    { scientificName: "Monstera adansonii", confidence: 0.04 },
  ]);
  assert.equal(out.isPlant?.probability, 0.99);
  assert.equal(out.disease?.name, "Bacterial spot");
});

test("normalizePlantId tolerates empty payloads", () => {
  assert.deepEqual(normalizePlantId({}).species, []);
});

test("normalizePlantNet maps results into species suggestions", () => {
  const out = normalizePlantNet({
    results: [
      { score: 0.87, species: { scientificNameWithoutAuthor: "Monstera deliciosa" } },
      { score: 0.06, species: { scientificNameWithoutAuthor: "Philodendron gloriosum" } },
      { score: 0.01, species: {} },
    ],
  });
  assert.deepEqual(out.species, [
    { scientificName: "Monstera deliciosa", confidence: 0.87 },
    { scientificName: "Philodendron gloriosum", confidence: 0.06 },
  ]);
});

test("normalizePlantNet drops entries without a scientific name", () => {
  const out = normalizePlantNet({ results: [{ score: 0.9, species: {} }] });
  assert.deepEqual(out.species, []);
});

test("imageFromDataUrl keeps the real MIME type (Android sends JPEG, web sends WebP)", () => {
  const jpeg = Buffer.from([0xff, 0xd8, 0xff, 0xe0, 0, 0, 0, 0]).toString("base64");
  const fromAndroid = imageFromDataUrl(`data:image/jpeg;base64,${jpeg}`);
  assert.equal(fromAndroid.mime, "image/jpeg");
  assert.equal(fromAndroid.ext, "jpg");
  assert.deepEqual(fromAndroid.bytes, Buffer.from(jpeg, "base64"));

  const webp = Buffer.from("RIFF\0\0\0\0WEBPxxxx").toString("base64");
  assert.equal(imageFromDataUrl(`data:image/webp;base64,${webp}`).mime, "image/webp");
  assert.equal(imageFromDataUrl(`data:image/png;base64,${jpeg}`).ext, "png");
});

test("imageFromDataUrl sniffs bare base64 without a data-url prefix", () => {
  const png = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]).toString("base64");
  assert.equal(imageFromDataUrl(png).mime, "image/png");
  const jpeg = Buffer.from([0xff, 0xd8, 0xff, 0xe0, 0, 0, 0, 0]).toString("base64");
  assert.equal(imageFromDataUrl(jpeg).mime, "image/jpeg");
});