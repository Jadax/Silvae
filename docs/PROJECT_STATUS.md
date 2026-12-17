# Silvae project status

Updated: 17 December 2026 (release 0.5.1)

## Current position

Silvae is live on the web at **https://silvae.vercel.app** (auto-deploys from `main`)
and is published on Google Play as `org.silvae` under Astraiva. The codebase is
at release 0.5.1: the web PWA, the native Android app, the shared care engine
and the Vercel API functions all build and pass their tests.

The Play Store listing was last updated on 12 August 2026 (0.4.x). Release
0.5.1 (versionCode 7) has been built and signed locally at
`apps/android/app/build/outputs/bundle/release/app-release.aab` and needs to be
uploaded in Play Console with the notes in
`apps/android/store-assets/text/whats_new.txt`.

## What works now

- Mandatory accounts (email/password and Google) on web and Android; no guest
  mode. In-app account and data deletion on both platforms.
- Web PWA and native Android app (Kotlin, Jetpack Compose, Room, Hilt).
- Full two-way Firestore sync on both platforms for plants, care history,
  journal entries/photos/comments and synced preferences (pets, fertiliser).
  Offline edits queue and send when back online. Signing out wipes the device.
- Shared care engine: pot size, pot type, soil and hemisphere-aware seasons
  shape watering and feeding; glass pots get a weekly water refresh; "still
  moist" pushes the next watering back; feeding plans use your own fertiliser
  and label dose.
- 400-species catalog and care guides, pet-safety flags, and "best for your
  area" estimates from the saved location.
- Plant Doctor: photo identification through the `/api/identify` proxy (Plant.id
  first, PlantNet fallback) plus an on-device symptom checklist, pest cheat
  sheet and diagnosis. Camera and album photo input on web and Android.
- Growth journal: photos, notes, comments, before/after comparison, health
  checks on a journal photo, and save a Doctor photo into a plant's journal.
- Weather-aware care via `/api/weather` (Open-Meteo, Firestore-cached, Cape Town
  region next to `africa-south1`).
- Daily watering reminders on Android (WorkManager + notifications).
- Firestore security rules and indexes deployed; 400 species seeded.

## Issues to address next

### P0: finish production setup

- **Set `PLANTNET_API_KEY` (or `PLANT_ID_API_KEY`) in Vercel project env.** With
  neither key set, `/api/identify` returns 503 `no_key` and the app shows
  "Photo ID isn't set up on this server yet". There are no identification
  results in the Firestore cache yet, so photo ID has never succeeded in
  production.
- **Upload the 0.5.1 AAB to Play Console** (Production or Internal testing),
  add the "What's new" text from `store-assets/text/whats_new.txt`, and submit.
  Until then Android users stay on 0.4.x, which does not sync care history or
  photos (users' local care history will backfill automatically the first time
  0.5.x runs).
- **GitHub Actions Play release is not configured.** No `play-production`
  environment, repo secrets or `SILVAE_API_BASE` variable exist in the repo
  settings, so the tag-based `android-release.yml` workflow would fail early.
  Either add those settings (`docs/RELEASE_SETUP.md`) or keep building and
  uploading releases manually.

### P1: quality and coverage

- Add Compose UI tests and smoke-test the release build on a physical device
  (sign-up, add plant, care logging, photo capture, journal, deletion).
- Add Firestore emulator tests for `packages/db/firestore.rules`.
- Add Playwright journeys for the web app (onboarding, add plant, care events,
  doctor, offline queue).
- Verify cross-device sync between a signed-in web session and Android.
- Update Store screenshots after the 0.5.x UI changes.

### Later

- On-device TFLite species/disease models (still a placeholder in
  `apps/android/.../ml/MlPlaceholder.kt`; no trained models in the repo).
- Photo storage in Cloudflare R2 (journal images currently sync through
  Firestore `photo_blobs`, compressed client-side).
- Sharing/invites are server-side only (the `/api/share-invite` endpoint
  exists and is auth-gated; no app UI yet) and there is no FCM push delivery.
- Translations, privacy data export, monitoring.

## UI/UX direction

The product should feel like a sunny windowsill: warm, calm, and forgiving.

| Role | Light | Dark | Use |
|---|---:|---:|---|
| Leaf green | `#2D7650` | `#72C895` | Primary actions, active navigation, success |
| Deep forest | `#205C3D` | `#92D9AB` | Strong text and emphasis |
| Warm cream | `#FFFAF0` | `#121B16` | App background |
| Soft sage | `#DCEBDD` | `#274936` | Selected states and calm panels |
| Sunflower | `#F2B84B` | `#F1BD58` | Cheerful calls-to-action and today states |
| Peach | `#FFE2C5` | `#4C3326` | Gentle warnings and helper cards |

Interaction rules:

- Keep four primary destinations: My garden, Discover, Plant doctor, and You.
- Use a bottom navigation bar on phones and a top navigation bar on wider screens.
- Make the next useful action visually obvious; advanced detail stays secondary.
- Use plain verbs, friendly empty states, 44-48 px minimum touch targets, and never rely on colour alone.
- Keep web and Android visually related through tokens and navigation, while following each platform's interaction conventions.
- All copy is plain, human-written English: no filler, no em dashes, no AI phrasing.
