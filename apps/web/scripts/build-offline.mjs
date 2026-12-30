// Builds the web app in its offline local-only mode, ignoring any local Firebase config.
process.env.VITE_FIREBASE_CONFIG = "";
const { build } = await import("vite");
await build({ mode: "production" });
