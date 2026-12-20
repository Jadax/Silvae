import { z } from "zod";
import { admin, requireUid, AuthError } from "../lib/firebase.js";
import { verifyLifetime, verifySubscription } from "../lib/play.js";

const Body = z.object({
  kind: z.enum(["subscription", "lifetime"]),
  productId: z.string().min(1),
  purchaseToken: z.string().min(8).max(4096),
});

export const SUBSCRIPTION_ID = "silvae_plus";
export const LIFETIME_ID = "silvae_plus_lifetime";

/**
 * Verify a Google Play purchase and grant the Silvae Plus entitlement.
 * Called by the Android app right after a purchase (and on every app start to
 * pick up renewals). The purchase token comes from the client, so it is always
 * checked against the Play Developer API before anything is written.
 */
export default async function handler(req: Request): Promise<Response> {
  if (req.method !== "POST") return new Response("Method Not Allowed", { status: 405 });

  let uid: string;
  try {
    uid = await requireUid(req);
  } catch (err) {
    if (err instanceof AuthError) return Response.json({ error: "unauthorized" }, { status: 401 });
    throw err;
  }

  const parsed = Body.safeParse(await req.json().catch(() => null));
  if (!parsed.success) return Response.json({ error: "invalid_body" }, { status: 400 });
  const { kind, productId, purchaseToken } = parsed.data;

  try {
    if (kind === "subscription") {
      if (productId !== SUBSCRIPTION_ID) return Response.json({ error: "unknown_product" }, { status: 400 });
      const check = await verifySubscription(purchaseToken, productId);
      await admin().db.collection("entitlements").doc(uid).set(
        {
          plus: check.active,
          productId,
          kind,
          source: "android",
          expiresAt: check.expiresAt ?? null,
          updatedAt: new Date().toISOString(),
        },
        { merge: true },
      );
      return Response.json({ plus: check.active, expiresAt: check.expiresAt ?? null });
    }

    if (productId !== LIFETIME_ID) return Response.json({ error: "unknown_product" }, { status: 400 });
    const ok = await verifyLifetime(purchaseToken, productId);
    if (ok) {
      await admin().db.collection("entitlements").doc(uid).set(
        {
          plus: true,
          productId,
          kind: "lifetime",
          source: "android",
          expiresAt: null,
          updatedAt: new Date().toISOString(),
        },
        { merge: true },
      );
    }
    return Response.json({ plus: ok, expiresAt: null });
  } catch (err) {
    console.warn("verify-purchase failed", err);
    return Response.json({ error: "verification_unavailable" }, { status: 502 });
  }
}
