import { SignJWT, importPKCS8 } from "jose";

/**
 * Google Play Developer API client for verifying Silvae Plus purchases.
 *
 * Uses the Play publisher service account (PLAY_SERVICE_ACCOUNT_JSON) to
 * verify purchase tokens server-side before granting an entitlement. Tokens
 * come from the client and are attacker-controlled, so they are never trusted
 * without asking Google.
 */

const APP_ID = "org.silvae";
const SCOPE = "https://www.googleapis.com/auth/androidpublisher";

let cachedToken: { value: string; expiresAt: number } | null = null;

interface ServiceAccount {
  client_email: string;
  private_key: string;
}

function serviceAccount(): ServiceAccount {
  const raw = process.env.PLAY_SERVICE_ACCOUNT_JSON;
  if (!raw) throw new Error("PLAY_SERVICE_ACCOUNT_JSON env var is required");
  return JSON.parse(raw) as ServiceAccount;
}

async function accessToken(): Promise<string> {
  const now = Math.floor(Date.now() / 1000);
  if (cachedToken && cachedToken.expiresAt > now + 60) return cachedToken.value;
  const sa = serviceAccount();
  const key = await importPKCS8(sa.private_key.replace(/\\n/g, "\n"), "RS256");
  const jwt = await new SignJWT({ scope: SCOPE })
    .setProtectedHeader({ alg: "RS256", typ: "JWT" })
    .setIssuer(sa.client_email)
    .setAudience("https://oauth2.googleapis.com/token")
    .setIssuedAt(now)
    .setExpirationTime(now + 3600)
    .sign(key);
  const res = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      grant_type: "urn:ietf:params:oauth:grant-type:jwt-bearer",
      assertion: jwt,
    }),
  });
  if (!res.ok) throw new Error("play_auth_failed");
  const data = (await res.json()) as { access_token: string; expires_in?: number };
  cachedToken = { value: data.access_token, expiresAt: now + (data.expires_in ?? 3600) };
  return cachedToken.value;
}

export interface SubscriptionCheck {
  active: boolean;
  expiresAt?: string;
  productId?: string;
  state?: string;
}

/** States where the subscriber still has access (canceled = paid up until expiry). */
const ACTIVE_SUBSCRIPTION_STATES = new Set([
  "SUBSCRIPTION_STATE_ACTIVE",
  "SUBSCRIPTION_STATE_IN_GRACE_PERIOD",
  "SUBSCRIPTION_STATE_CANCELED",
]);

/** Verify a subscription purchase token against the Play Developer API. */
export async function verifySubscription(
  purchaseToken: string,
  expectedProductId: string,
): Promise<SubscriptionCheck> {
  const token = await accessToken();
  const res = await fetch(
    `https://androidpublisher.googleapis.com/androidpublisher/v3/applications/${APP_ID}/purchases/subscriptionsv2/tokens/${encodeURIComponent(purchaseToken)}`,
    { headers: { Authorization: `Bearer ${token}` } },
  );
  if (res.status === 400 || res.status === 404 || res.status === 410) return { active: false };
  if (!res.ok) throw new Error("play_upstream");
  const data = (await res.json()) as {
    subscriptionState?: string;
    lineItems?: { productId?: string; expiryTime?: string }[];
  };
  const items = data.lineItems ?? [];
  const ours = items.find((item) => item.productId === expectedProductId);
  const expiry = items.reduce((latest, item) => {
    const t = item.expiryTime ? Date.parse(item.expiryTime) : 0;
    return t > latest ? t : latest;
  }, 0);
  const active =
    Boolean(data.subscriptionState && ACTIVE_SUBSCRIPTION_STATES.has(data.subscriptionState)) &&
    Boolean(ours) &&
    expiry > Date.now();
  return {
    active,
    ...(expiry ? { expiresAt: new Date(expiry).toISOString() } : {}),
    ...(ours?.productId ? { productId: ours.productId } : {}),
    ...(data.subscriptionState ? { state: data.subscriptionState } : {}),
  };
}

/** Verify a one-time (lifetime) product purchase token. */
export async function verifyLifetime(purchaseToken: string, productId: string): Promise<boolean> {
  const token = await accessToken();
  const res = await fetch(
    `https://androidpublisher.googleapis.com/androidpublisher/v3/applications/${APP_ID}/purchases/products/${encodeURIComponent(productId)}/tokens/${encodeURIComponent(purchaseToken)}`,
    { headers: { Authorization: `Bearer ${token}` } },
  );
  if (res.status === 400 || res.status === 404 || res.status === 410) return false;
  if (!res.ok) throw new Error("play_upstream");
  const data = (await res.json()) as { purchaseState?: number };
  return data.purchaseState === 0; // 0 = Purchased, 1 = Canceled, 2 = Pending
}
