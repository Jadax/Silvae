/**
 * Free photo-identification quota and entitlement checks.
 *
 * Photography calls cost real money upstream (PlantNet/Plant.id), so the free
 * tier gets a small monthly allowance while Silvae Plus is unlimited. Kept as
 * pure helpers so the rules are easy to unit test.
 */

/** Free photo IDs (identify calls that hit the upstream service) per month. */
export const FREE_MONTHLY_LIMIT = 5;

/** The calendar month as YYYY-MM in UTC, used to bucket usage. */
export function monthKey(date: Date): string {
  return `${date.getUTCFullYear()}-${String(date.getUTCMonth() + 1).padStart(2, "0")}`;
}

/** When the monthly allowance resets: midnight UTC on the first of next month. */
export function nextMonthStart(date: Date): Date {
  return new Date(Date.UTC(date.getUTCFullYear(), date.getUTCMonth() + 1, 1, 0, 0, 0));
}

export interface Entitlement {
  plus?: boolean;
  expiresAt?: string | null;
}

/** Whether a stored entitlement still grants Silvae Plus at `now`. Null expiry = lifetime. */
export function entitlementActive(ent: Entitlement | undefined, now: Date): boolean {
  if (!ent?.plus) return false;
  if (!ent.expiresAt) return true;
  const expires = Date.parse(ent.expiresAt);
  return Number.isFinite(expires) && expires > now.getTime();
}

/** How many of this month's free photo IDs have been used. */
export function usedThisMonth(usage: { month?: unknown; count?: unknown } | undefined, month: string): number {
  if (!usage || usage.month !== month) return 0;
  const n = Number(usage.count ?? 0);
  return Number.isFinite(n) && n > 0 ? Math.floor(n) : 0;
}
