# Silvae project status

Updated: 30 December 2026 (release 0.6.2)

## Current position

Silvae is live on the web at **https://silvae.vercel.app** (auto-deploys from `main`)
and on Google Play as `org.silvae` (0.6.1 live; 0.6.2 in review on Play (versionCode 13, tag v0.6.2): "Still moist" logs a soil
check and reminds tomorrow, "Watered today" and "Checked today, still damp" on garden
cards, Android parity and "Why this schedule?"). The web PWA, the native Android app, the shared care engine and the
Vercel API functions all build and pass their tests. Releases are automated:
pushing a `v*` tag builds a signed AAB, uploads it to Google Play's internal
track and creates a GitHub release; promoting to production is done in Play
Console.

## Monetisation (Silvae Plus)

Guardrails: the core app stays free, with **no ads and no data selling, ever**.
A small monthly photo-ID allowance keeps the paid identification API under
control; an optional **Silvae Plus** plan makes photo IDs unlimited.

- **Free plan:** every care feature (watering and feeding plans, care history,
  growth journal, 400-species library, Plant Doctor symptom checklist, reminders,
  weather) plus **5 photo IDs per calendar month**. Cached results for a photo
  already identified are free.
- **Silvae Plus (Android, via Google Play Billing):**
  - Subscription product `silvae_plus` with base plans `monthly` (R49/month)
    and `yearly` (R299/year).
  - One-time product `silvae_plus_lifetime` (R599, lifetime). Play localises
    prices for other countries automatically.
  - Unlocks unlimited photo IDs and photo health checks. Everything else stays
    free.
- **Enforcement:** `POST /api/identify` checks `entitlements/{uid}` (granted by
  `POST /api/verify-purchase` after server-side Google Play Developer API
  verification) and a per-user monthly counter in `usage/{uid}`. Over the limit
  it returns HTTP 429 `quota_exceeded`; clients show an upgrade message.
- **Server env:** `PLAY_SERVICE_ACCOUNT_JSON` (Play publisher service account)
  is required on Vercel for purchase verification.
- **Merchant account:** Google Payments profile for ASTRAIVA (PTY) LTD created
  and linked to Play Console (payments profile 1926-1604-8732). Products are
  created in Play Console after the first build with Billing Library 8 is
  uploaded (Play requires the app to declare billing before products appear).
- **Play Console service account permissions:** `play-publisher@silvae.iam.gserviceaccount.com`
  needs app access to Silvae with View app information, **View financial data**
  and **Manage orders and subscriptions** (plus Release to production/testing
  for publishing). Purchase APIs return 401 until the financial permissions
  propagate (minutes to hours after saving).
- **Products live in Play Console (checked 31 Dec 2026):** subscription
  `silvae_plus` with base plans `monthly` and `yearly` both active in 175
  countries, and one-time product `silvae_plus_lifetime` with purchase option
  `buy` active in 174 countries. Play display prices in South Africa (15% VAT
  included): ZAR 55.99/month, ZAR 344.99/year, ZAR 689.99 lifetime. US:
  USD 2.79/month, USD 16.99/year, USD 33.99 lifetime. Base prices before VAT
  are R49 / R299 / R599. The app reads localized Play prices and never
  hardcodes them. Licence testers list "Silvae testers" includes
  sharma.tushant@gmail.com, so test purchases are free while that account is a
  licence tester; a real-device purchase and restore still needs that check.
- **Promo codes (checked 31 Dec 2026):** promotion `132035040` "Silvae Plus
  Lifetime launch codes", one-time `silvae_plus_lifetime`, 50 codes, 31 Dec
  2026 to 28 Feb 2027, scheduled, 0 of 50 redeemed so far. Private ledger: 2
  codes marked used (one mis-sent to u/AnoncracyHQ, one voided after a mod
  comment mis-send to u/cozygames-ModTeam), 48 left.
- **Release notes file:** `apps/android/store-assets/text/whats_new.txt` (0.6.0).

### 0.6.1 hardening (30 Dec 2026)

- Removed ACCESS_FINE_LOCATION. Android now requests coarse (city-level) location only, which
  clears the Play Console "Location permissions" task (minimum scope policy) and is all the
  weather lookup needs. New bundles no longer trip the declaration requirement. App content now
  shows "You've caught up with everything" after the 0.6.1 bundle was added to the release.
- Remote plant deletion now cleans up local care events and journal files on the other device.
- Silvae Plus screen explains when Google Play is not available on the device.
- PlusRules unit tests (5) added; lint is 0 errors, 30 warnings (dependency advisories and KTX
  suggestions). QA report: docs/QA_REPORT_0.6.1.md.
- Marketing kit and growth docs are in marketing/ (launch kit, growth playbook, SEO keywords,
  pricing research, actions log). Play listing has new framed screenshots
  (apps/android/store-assets/marketing-v0.6.1/). Astraiva website has new Silvae hero images, a
  watering guide and a free pet-safe plant checker.
- 50 one-time promo codes for Silvae Plus Lifetime were created in Play Console (scheduled
  31 Dec 2026 to 28 Feb 2027); the CSV is kept outside the repo. A 26 second demo Short from the
  real 0.6.1 screens is live on @AstraivaApps (https://youtube.com/shorts/be0XpC5yNSY).
- Reddit code bot (`scripts/reddit_code_bot.py`, notes in `marketing/reddit-code-bot.md`) answers
  Reddit DMs, chat requests and comment replies asking for a code with one lifetime tester code per
  person. Scheduled task "Silvae Reddit Code Bot" runs a pass twice a day at 08:50 and 18:50 SAST
  (baseline 30 Dec 2026 14:15 SAST). Launch copy now offers "DM me for a free lifetime code, it's a test code, no review
  needed" in `marketing/launch-kit.md`.

### 0.6.2 tester feedback fixes (30 Dec 2026)

- A tester compared two pots of the same plant (terracotta and plastic) and wanted
  "watered today" on one and "checked today, still damp" on the other after tapping
  Watered or Still moist on each. Before this, Still moist pushed the reminder by 30% of
  the interval without logging anything, so the diary and cards could not tell what was
  done.
- Still moist now logs a `moist_check` care event and sets that plant's next reminder to
  tomorrow. The next watering still counts from the latest real watering.
- Web garden cards show "Watered today" or "Checked today, still damp" (and "Refreshed
  today" for glass pots). Web care history shows "Checked, still damp"; deleting a check
  or a watering reschedules from what is left.
- Android gets Still moist in the garden list (due plants) and plant screen, the same
  today notes on garden cards, event label and cloud sync support for `moist_check`, and
  a "Why this schedule?" card showing interval modifiers.
- Checks: core tests 32, web tests 38 (3 new for still-moist), Android unit tests 30
  (4 new), web build, typecheck and data validation pass. QA notes:
  docs/QA_REPORT_0.6.2.md.

## What works now

- Mandatory accounts (email/password and Google, with account linking when a
  Google sign-in matches an existing password account) on web and Android.
  In-app account and data deletion on both platforms.
- Android Google Sign-In works for Play builds: all Play App Signing
  certificate fingerprints (current, post-quantum and previous) are registered
  in Firebase.
- Web PWA and native Android app (Kotlin, Jetpack Compose, Room, Hilt) with
  two-way Firestore sync for plants, care history, journal entries/photos,
  comments and synced preferences. Offline edits queue and send on reconnect;
  signing out wipes the device.
- Shared care engine: pot size, pot type, soil and hemisphere-aware seasons
  shape watering and feeding; glass pots get a weekly water refresh; "still
  moist" pushes the next watering back; feeding plans use your own fertiliser
  and label dose.
- 400-species catalog and care guides, pet-safety flags, and area/season fit
  estimates from the saved location.
- Plant Doctor: photo identification through `/api/identify` (Plant.id first,
  PlantNet fallback, 90-day result cache) plus an on-device symptom checklist,
  pest cheat sheet and diagnosis. Camera and album photo input on web and
  Android. Photo ID is limited to 5 free IDs/month; unlimited with Silvae Plus.
- Growth journal: photos, notes, comments, before/after comparison, health
  checks on a journal photo, and save a Doctor photo into a plant's journal.
- Weather-aware care via `/api/weather` (Open-Meteo, Firestore-cached, Cape Town
  region next to `africa-south1`).
- Daily watering reminders on Android (WorkManager + notifications).
- Silvae Plus: Android billing integration, server-side purchase verification,
  entitlement storage in Firestore, Plus screen and account cards.
- Firestore security rules and indexes deployed; 400 species seeded.

## 0.6.0 release status (Silvae Plus)

Done:
1. `PLAY_SERVICE_ACCOUNT_JSON` is set on Vercel Production and deployed.
2. Tag `v0.6.0` built and uploaded versionCode 11 to the internal track; CI green.
3. Play Console products are active: subscription `silvae_plus` (base plans
   `monthly` R49, `yearly` R299) and one-time product `silvae_plus_lifetime`
   (R599). The play-publisher service account has View financial data and
   Manage orders and subscriptions so purchase verification reaches the Play
   Developer API.
4. Licence tester list "Silvae testers" contains sharma.tushant@gmail.com.
5. Production release 11 (0.6.0) with en-GB release notes, plus the updated
   store listing (name "Silvae: Plant Care & ID", new short and full
   descriptions) were submitted together and are in review.

Still to check on a real phone once 0.6.0 is approved:
- Test purchase (subscription monthly/yearly and lifetime) with the licence
  tester account in Play Store; confirm Plus activates, restore works and
  Manage subscription opens Play.
- Confirm the free quota message appears after 5 photo IDs in a month and that
  Plus removes the limit on the device.

### Next improvements

- Server-side subscription status refresh on a schedule (without the app
  opening), e.g. a small cron or checking entitlement expiry in `/api/identify`
  (expired subscriptions already stop counting as Plus because `expiresAt` is
  checked on every request).
- Revenue reporting: Real-time Developer Notifications (Pub/Sub) for
  renewals/cancellations if Plus takes off.
- On-device TFLite models and cloud photo storage (R2) remain future work.
- Translations and more growth/SEO work (prerendered species pages, sitemap).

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
