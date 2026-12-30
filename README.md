# Silvae 🌱

Plant care platform: web PWA (reference implementation) + native Android. A free account keeps your plants and care history safe and synced across devices. Core care is free for everyone, with no ads and no data selling. An optional **Silvae Plus** plan (Google Play subscription or one-time lifetime purchase) unlocks unlimited photo IDs.

[Google Play](https://play.google.com/store/apps/details?id=org.silvae) · [Web app](https://silvae.vercel.app) · [Website and guides](https://astraiva.app/apps/silvae.html) · [26 second demo](https://youtube.com/shorts/be0XpC5yNSY)

![Silvae garden screen](apps/android/store-assets/marketing-v0.6.1/01_garden_never_forget.png)

## Monetisation guardrails

- Free core: watering and feeding plans, care history, growth journal, 400-species library, symptom checklist, reminders, weather. No ads. No data selling. Ever.
- Silvae Plus (optional): unlimited photo IDs and photo health checks. Free accounts get 5 photo IDs per calendar month; cached results are free.
- Purchases go through Google Play Billing and are verified server-side with the Google Play Developer API (`PLAY_SERVICE_ACCOUNT_JSON` on Vercel). Entitlement lives in Firestore (`entitlements/{uid}`), so Android and web share it.

## Stack (all free tier, see §6 of the blueprint)

- Firebase Auth + Firestore (Spark) · Vercel Hobby serverless · Cloudflare R2 photos
- React + Vite + TanStack Query + Dexie (web PWA) · Kotlin + Jetpack Compose (Android)
- TFLite on-device species/disease models · Gemma 3 1B chat (opt-in download)
- Open-Meteo (weather) · Plant.id → PlantNet → TFLite identification pipeline
- Google Play Billing (Silvae Plus) · Google Play Developer API (purchase verification)

## Layout

```
apps/web          React + Vite + TanStack Query + Dexie (PWA)
apps/android      Kotlin + Jetpack Compose (MVVM, Clean Architecture)
packages/core     shared TS: DTOs (zod), care engine, weather math, placement
packages/api      OpenAPI spec + generated client
packages/db       Firestore schema + rules + indexes (source of truth)
server/functions  Vercel serverless (TS): identify proxy, weather proxy, purchase verification, share/notify
data/species      seeded care dataset (JSON, per-species)
data/disease      symptom → disease mapping tables
ml/               training/eval notebooks + model conversion (Colab, free)
docs/             this blueprint, CONTENT.md, SECURITY.md
```

## Quickstart

```bash
pnpm install
cp .env.example apps/web/.env.local   # fill in VITE_FIREBASE_CONFIG - required, accounts are mandatory
pnpm dev          # apps/web at http://localhost:5173
```

## Android

Open `apps/android` in Android Studio (minSdk 26).

## Docs

- **Architecture, constraints, quotas, roadmap:** [`docs/SILVAE_BLUEPRINT.md`](docs/SILVAE_BLUEPRINT.md)
- **Current status and release steps:** [`docs/PROJECT_STATUS.md`](docs/PROJECT_STATUS.md)

## Testers wanted

Silvae is free and I read every reply myself. If you have 10 minutes, try one plant, tap
Still moist on one and Watered on another, and tell me what confuses you. Guide:
[`docs/TESTERS.md`](docs/TESTERS.md). Send feedback from You > Send feedback in the app or
email astraiva.apps@gmail.com. No review or rating needed.

## Docs & marketing

- QA report 0.6.1: `docs/QA_REPORT_0.6.1.md`
- `marketing/launch-kit.md`, `marketing/growth-playbook-2026-12-30.md`, `marketing/seo-keywords-2026-12-30.md`, `marketing/pricing-research-2026-12-30.md`
- Free web tools and guides on astraiva.app: `guides/how-often-to-water-houseplants.html`, `tools/pet-safe-plants.html` (generators in `scripts/make_water_guide.py`, `scripts/make_pet_safe_tool.py`)
- Store graphics: `scripts/make_store_screenshots.py` (raw screens in `apps/android/store-assets/screens-v0.6.1/`, framed output in `marketing-v0.6.1/`)
- Demo Short: `scripts/make_demo_video_silvae.py` -> `marketing/demo/silvae_demo_25s_vertical.mp4` (published on @AstraivaApps: https://youtube.com/shorts/be0XpC5yNSY)
- Play promo codes: 50 one-time codes for `silvae_plus_lifetime` (kept outside the repo, never commit the CSV)
- Reddit code bot: `scripts/reddit_code_bot.py` and `marketing/reddit-code-bot.md` (answers Reddit code requests with one lifetime tester code per person; scheduled every 5 minutes on this PC)

## License

MIT (app). Models/data per their own licenses.
