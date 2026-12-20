import { z } from "zod";
import { admin, requireUid, AuthError } from "../lib/firebase.js";
import {
  FREE_MONTHLY_LIMIT,
  entitlementActive,
  monthKey,
  nextMonthStart,
  usedThisMonth,
  type Entitlement,
} from "../lib/quota.js";

const Body = z.object({
  imageFingerprint: z.string().min(8),
  base64: z.string().optional(),
  latitude: z.number().optional(),
  longitude: z.number().optional(),
});

// Cache docs: single `caches` collection with kind-prefixed ids (`id:{fingerprint}`)
// so the path stays a valid one-segment collection reference for every SDK.
const CACHE_COLLECTION = "caches";
const cacheDocId = (fingerprint: string): string => `id:${fingerprint}`;
const TTL_MS = 90 * 24 * 60 * 60 * 1000; // ~90 days: same photo never costs again

export interface IdentifySpecies {
  scientificName: string;
  confidence?: number;
}

export interface IdentifyResponse {
  cached: boolean;
  species: IdentifySpecies[];
  isPlant?: { probability?: number };
  isHealthy?: { probability?: number; binary?: boolean };
  disease?: { name?: string; probability?: number };
}

interface PlantIdPayload {
  result?: {
    is_plant?: { probability?: number };
    is_healthy?: { probability?: number; binary?: boolean };
    classification?: { suggestions?: { name?: string; probability?: number }[] };
    disease?: { suggestions?: { name?: string; probability?: number }[] };
  };
}

interface PlantNetPayload {
  results?: {
    score?: number;
    species?: { scientificNameWithoutAuthor?: string };
  }[];
}

/**
 * Normalize the raw PlantNet v2 identification payload into the public
 * `IdentifyResponse` shape. PlantNet has no health/disease fields, so only
 * the species suggestions are carried across. Kept pure for testability.
 */
export function normalizePlantNet(payload: unknown): Omit<IdentifyResponse, "cached"> {
  const p = payload as PlantNetPayload;
  return {
    species: (p?.results ?? [])
      .filter(
        (r) => typeof r?.species?.scientificNameWithoutAuthor === "string",
      )
      .map((r) => ({
        scientificName: r.species!.scientificNameWithoutAuthor!,
        ...(typeof r.score === "number" ? { confidence: r.score } : {}),
      })),
  };
}

/**
 * Normalize the raw Plant.id v3 identification payload into the public
 * `IdentifyResponse` shape (openapi.yaml). Kept pure for testability.
 */
export function normalizePlantId(payload: unknown): Omit<IdentifyResponse, "cached"> {
  const p = payload as PlantIdPayload;
  const suggestions = p?.result?.classification?.suggestions ?? [];
  const disease = p?.result?.disease?.suggestions?.[0];
  const isHealthy = p?.result?.is_healthy;
  return {
    species: suggestions
      .filter((s): s is { name: string; probability?: number } => typeof s?.name === "string" && s.name.length > 0)
      .map((s) => ({ scientificName: s.name, confidence: s.probability })),
    ...(typeof p?.result?.is_plant?.probability === "number"
      ? { isPlant: { probability: p.result.is_plant.probability } }
      : {}),
    ...(isHealthy && typeof isHealthy.probability === "number"
      ? { isHealthy: { probability: isHealthy.probability, binary: isHealthy.binary } }
      : {}),
    ...(disease && typeof disease.name === "string" && disease.name.length > 0
      ? { disease: { name: disease.name, probability: disease.probability } }
      : {}),
  };
}

async function tryPlantId(
  base64: string,
  latitude?: number,
  longitude?: number,
): Promise<Response> {
  const key = process.env.PLANT_ID_API_KEY!;
  const upstream = await fetch("https://api.plant.id/v3/identifications", {
    method: "POST",
    headers: { "Content-Type": "application/json", "Api-Key": key },
    body: JSON.stringify({ images: [base64], latitude, longitude, health: "auto" }),
  });
  if (upstream.status === 429) {
    return Response.json(
      { error: "budget_exhausted", hint: "fall back to PlantNet → manual search" },
      { status: 429 },
    );
  }
  if (!upstream.ok) {
    return Response.json({ error: "upstream", status: upstream.status }, { status: 502 });
  }
  const payload = await upstream.json();
  return Response.json({ cached: false, source: "plant-id", ...normalizePlantId(payload) });
}

/**
 * Split an image data URL into raw bytes plus a matching MIME type and file
 * extension. PlantNet only accepts JPEG and PNG, so every upload is labelled
 * with its real type (older clients may send bare base64 with no prefix; the
 * magic bytes are sniffed in that case).
 */
export function imageFromDataUrl(input: string): { bytes: Buffer; mime: string; ext: string } {
  const match = /^data:([^;,]+)?(?:;base64)?,/i.exec(input);
  const comma = input.indexOf(",");
  const raw = match && comma >= 0 ? input.slice(comma + 1) : input;
  const bytes = Buffer.from(raw, "base64");
  const declared = match?.[1]?.toLowerCase();
  if (declared === "image/png") return { bytes, mime: "image/png", ext: "png" };
  if (declared === "image/webp") return { bytes, mime: "image/webp", ext: "webp" };
  if (declared === "image/jpeg" || declared === "image/jpg") return { bytes, mime: "image/jpeg", ext: "jpg" };
  // No usable prefix: sniff the magic bytes.
  if (bytes.length >= 8 && bytes[0] === 0x89 && bytes[1] === 0x50 && bytes[2] === 0x4e && bytes[3] === 0x47) {
    return { bytes, mime: "image/png", ext: "png" };
  }
  if (
    bytes.length >= 12 &&
    bytes.toString("ascii", 0, 4) === "RIFF" &&
    bytes.toString("ascii", 8, 12) === "WEBP"
  ) {
    return { bytes, mime: "image/webp", ext: "webp" };
  }
  return { bytes, mime: "image/jpeg", ext: "jpg" };
}

async function tryPlantNet(base64: string, latitude?: number, longitude?: number): Promise<Response> {
  const key = process.env.PLANTNET_API_KEY!;
  const project = process.env.PLANTNET_PROJECT ?? "all";
  const { bytes, mime, ext } = imageFromDataUrl(base64);
  const form = new FormData();
  form.append("images", new Blob([new Uint8Array(bytes)], { type: mime }), `plant.${ext}`);
  if (typeof latitude === "number") form.append("latitude", String(latitude));
  if (typeof longitude === "number") form.append("longitude", String(longitude));

  const upstream = await fetch(
    `https://my-api.plantnet.org/v2/identify/${encodeURIComponent(project)}?api-key=${encodeURIComponent(key)}`,
    { method: "POST", body: form },
  );
  if (upstream.status === 429) {
    return Response.json(
      { error: "budget_exhausted", hint: "fall back to TFLite → manual search" },
      { status: 429 },
    );
  }
  if (!upstream.ok) {
    return Response.json({ error: "upstream", status: upstream.status }, { status: 502 });
  }
  const payload = await upstream.json();
  return Response.json({ cached: false, source: "plantnet", ...normalizePlantNet(payload) });
}

export default async function handler(req: Request): Promise<Response> {
  if (req.method !== "POST") return new Response("Method Not Allowed", { status: 405 });

  // Plant.id/PlantNet quota is a shared, cost-sensitive pool (blueprint D-4) —
  // require a real account so an anonymous script can't drain the daily budget.
  let uid: string;
  try {
    uid = await requireUid(req);
  } catch (err) {
    if (err instanceof AuthError) return Response.json({ error: "unauthorized" }, { status: 401 });
    throw err;
  }

  const parsed = Body.safeParse(await req.json());
  if (!parsed.success) {
    return Response.json({ error: "invalid_body", issues: parsed.error.issues }, { status: 400 });
  }
  const { imageFingerprint, base64, latitude, longitude } = parsed.data;

  // Firestore cache is best-effort: a missing FIREBASE_SERVICE_ACCOUNT or quota
  // problem must never block identification (matches blueprint D-4 resilience).
  let db: ReturnType<typeof admin>["db"] | undefined;
  try {
    db = admin().db;
  } catch {
    db = undefined;
  }

  if (db) {
    try {
      const cached = await db.collection(CACHE_COLLECTION).doc(cacheDocId(imageFingerprint)).get();
      if (cached.exists) {
        const data = cached.data();
        const expiresAt = typeof data?.expiresAt === "string" ? Date.parse(data.expiresAt) : NaN;
        if (!Number.isFinite(expiresAt) || expiresAt > Date.now()) {
          return Response.json({ ...data, cached: true });
        }
        // Past its 90-day TTL: clear it and identify again.
        await cached.ref.delete().catch(() => undefined);
      }
    } catch {
      // cache read failed — fall through to upstream
    }
  }

  const now = new Date();
  const month = monthKey(now);

  // Silvae Plus is unlimited; free accounts get a small monthly allowance of
  // upstream photo identifications. Cache hits above are free and don't count.
  // Firestore trouble fails open so identification keeps working.
  let plus = false;
  if (db) {
    try {
      const ent = await db.collection("entitlements").doc(uid).get();
      plus = entitlementActive(ent.data() as Entitlement | undefined, now);
    } catch {
      plus = false;
    }
    if (!plus) {
      try {
        const usageSnap = await db.collection("usage").doc(uid).get();
        const used = usedThisMonth(usageSnap.data(), month);
        if (used >= FREE_MONTHLY_LIMIT) {
          return Response.json(
            {
              error: "quota_exceeded",
              limit: FREE_MONTHLY_LIMIT,
              resetAt: nextMonthStart(now).toISOString(),
            },
            { status: 429 },
          );
        }
      } catch {
        // usage read failed — allow the attempt
      }
    }
  }

  const plantIdKey = process.env.PLANT_ID_API_KEY;
  const plantNetKey = process.env.PLANTNET_API_KEY;
  if (!plantIdKey && !plantNetKey) {
    return Response.json(
      { error: "no_key", hint: "fall back to TFLite → PlantNet → manual search" },
      { status: 503 },
    );
  }
  if (!base64) {
    return Response.json({ error: "image_required" }, { status: 400 });
  }

  // Preferred provider is Plant.id (richer health/disease data). If it is not
  // configured, or it runs out of quota / is unavailable, fall back to the free
  // (non-commercial) PlantNet API before giving up.
  let res: Response;
  if (plantIdKey) {
    res = await tryPlantId(base64, latitude, longitude);
    if (plantNetKey && (res.status === 429 || res.status === 502)) {
      res = await tryPlantNet(base64, latitude, longitude);
    }
  } else {
    res = await tryPlantNet(base64, latitude, longitude);
  }
  if (!res.ok) return res;

  const result = (await res.json()) as Record<string, unknown>;
  if (db && !plus) {
    try {
      const usageRef = db.collection("usage").doc(uid);
      await db.runTransaction(async (tx) => {
        const snap = await tx.get(usageRef);
        const current = usedThisMonth(snap.data(), month);
        tx.set(
          usageRef,
          { month, count: current + 1, updatedAt: new Date().toISOString() },
          { merge: true },
        );
      });
    } catch {
      // usage tracking failed — the fresh result is still returned
    }
  }
  if (db) {
    try {
      await db
        .collection(CACHE_COLLECTION)
        .doc(cacheDocId(imageFingerprint))
        .set({ ...result, createdAt: new Date().toISOString(), expiresAt: new Date(Date.now() + TTL_MS).toISOString() });
    } catch {
      // cache write failed — the fresh result is still returned
    }
  }

  return Response.json(result);
}
