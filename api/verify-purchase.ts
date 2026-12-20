// Vercel function adapter; see `server/functions/api/verify-purchase.ts` (compiled to dist/ by the Vercel build).
import handler from "../server/functions/dist/api/verify-purchase.js";

// Named-method export uses Vercel's Web fetch-style API so the returned Response is sent.
export function POST(request: Request): Promise<Response> {
  return handler(request);
}
