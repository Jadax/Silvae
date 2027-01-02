# Changelog

## Unreleased

Web changes marked "live" are deployed; Android changes are in code for the next release unless noted.

- Add plant now shows a measuring guide for pot size: measure across the top opening, rim to
  rim, with typical pot sizes. Live on the web; Android has the same helper text in AddPlantScreen.
- After a "Still moist" check, the next reminder reads "Check soil tomorrow" on cards, plant
  detail and Android notifications, with "Water only if it's dry."
- "Still moist" now opens a small picker so the grower can pick the next soil-check day:
  tomorrow, in 2, 3 or 5 days, or any date. The chosen day is saved with the check and kept
  when the schedule is recalculated. Live on the web; Android still adds one day until parity.
- The web sign-in screen offers "Try it without an account" for local-only use; sign in later to sync.
- Custom plants take base watering days (1 to 60), feeding days (1 to 120) and feeding strength
  (gentle, standard, hungry). Pot, soil, weather, season and growth modifiers still apply.
- Add a plant can turn off watering reminders for plants watered automatically ("Skip watering
  reminders"), leaving feeding only. Live on the web; Android feed-only parity is planned for the
  next build.
- Onboarding fixes: text-link button styling, green location confirmation only on the first step,
  city autocomplete while typing, and a 400-species search hint.
- Tests: 45 web unit tests, 2 Playwright offline tests and 37 Android unit tests pass.

## 0.6.2 - 2026-12-30

A real soil check for "Still moist", clearer garden cards, and Android parity.

- Tapping "Still moist" on one plant now logs a "Checked, still damp" entry in its care
  history and moves only that plant's next reminder to tomorrow. It is no longer treated
  as a watering or a skipped reminder.
- Garden cards now show "Watered today" or "Checked today, still damp" (and "Refreshed
  today" for plants growing in water), so two pots of the same plant stay easy to tell
  apart after you care for them.
- Android now has the same "Still moist" button on due plants in the garden list and on
  the plant screen, along with a "Why this schedule?" breakdown that shows what pot type,
  pot size, soil, light and weather change in the watering interval.
- Web care history labels a soil check as "Checked, still damp". Deleting a check puts
  the schedule back to the last watering. Backdated checks and waterings reschedule from
  the latest of the two.
- New tests cover the still-moist schedule, rescheduling after a check, today's care
  notes, event labels and the terracotta versus plastic interval.

## 0.6.1 - 2026-12-30

Hardening and Play policy update.

- Android now asks for coarse (city-level) location only. The weather lookup and
  season need only your city, so the precise location permission was removed to
  meet Google Play's minimum scope location policy. Location setup still works
  the same way (one tap or search a city).
- Deleting a plant on another device now also removes its care history and
  journal photos locally, instead of leaving orphans on this phone.
- The Silvae Plus screen now explains when Google Play isn't available on the
  device (for example, a build without Play Store) instead of showing an empty list.
- Added unit tests for the cached Plus entitlement rules and the free photo-ID
  message.
- Smaller cleanups from lint (obsolete SDK check in the reminder channel setup).

## 0.6.0 - 2026-12-20

Silvae Plus, the optional way to support the app while keeping core care free.

- New optional Silvae Plus plan on Android via Google Play Billing: monthly and
  yearly subscriptions plus a one-time lifetime purchase. It unlocks unlimited
  photo IDs and photo health checks.
- The free plan keeps every care feature: watering and feeding plans, care
  history, growth journal, 400-species library, Plant Doctor symptom checklist,
  reminders and weather. It also includes 5 photo IDs per calendar month;
  cached results for a photo you already checked are free.
- Purchases are verified server-side with the Google Play Developer API
  (/api/verify-purchase). Entitlements live in Firestore with the account, so
  signing in on the web with the same account unlocks Plus there too.
- New Silvae Plus screen in the Android app (plans, restore purchases, manage
  subscription link) and a Silvae Plus card in You and on the web account page.
- Copy updated to match the new guardrails: free core care, no ads, no data
  selling. The "free forever" tagline is retired.
- Google Play payments profile created and linked; Play Billing Library 8 added
  (Play now requires v8 for new updates).

## 0.5.3 - 2026-12-18

- Fixed "Continue with Google" after picking a Google account when an
  email/password account already uses that email. Android and web now switch
  to sign-in, remember the Google credential, and link Google to the existing
  account after the password sign-in succeeds, so Google sign-in works from
  then on.
- Registered all Google Play signing certificate fingerprints (current,
  previous and post-quantum) on the Firebase Android app so Google Sign-In
  works in Play Store builds.
- Google sign-in errors on Android are now shown instead of silently ignored.

## 0.5.2 - 2026-12-17

- Fixed Google sign-in on Android for builds installed from Google Play. The
  Play App Signing certificate fingerprints were not registered with Firebase,
  so Play builds got a developer error (status 10) and the button appeared to
  do nothing. Both Play signing certificates are now added, which creates the
  Android OAuth clients the Play build needs.
- Android now shows a clear message when Google sign-in fails (cancelled,
  offline, or misconfigured build) instead of silently doing nothing.
- Updated google-services.json with the new OAuth client entries.

## 0.5.1 - 2026-12-17

Finishes the Android side of 0.5.0 and fixes photo identification on both platforms.

- Android can now take a photo with the camera as well as pick one from the
  album, in Add Plant, Plant Doctor and the growth journal. The camera writes
  to app-private storage through a FileProvider, so the rest of the app treats
  it exactly like a gallery photo.
- Android care history entries can be deleted from the plant screen, with a
  confirmation. Deleting a watering re-plans the next one from what is left.
- Android plant details can be edited after adding a plant: name, spot,
  indoor/outdoor, pot type and size, soil and notes. Changing the pot
  re-plans watering straight away.
- Android glass pots hide the soil choice and ask for a weekly water refresh,
  matching the web app. The water button says "Refresh" for them.
- Android photo ID uses the same catalog matching as the web app: cultivar
  names are stripped, superseded names (Sansevieria, Scindapsus aureus) and
  the Calathea/Goeppertia rename resolve to the right care guide, and the best
  suggestion that is actually in the catalog is picked.
- Android sign-in and sign-up get a Show/Hide password button.
- Android copy on the garden and sign-in screens was rewritten to match the
  web app (plain words, no filler).
- Photo identification now rejects expired cache entries instead of serving
  them forever. Uploads to PlantNet carry the real image type, so Android's
  JPEG photos are accepted.
- Web cache cleanup now queries only expired entries, instead of checking the
  first 50 cache documents and missing the rest.
- Web photo identification now sends JPEG instead of WebP. PlantNet rejects
  WebP, which made every web identification fail with a 502.
- CI runs the Android unit tests and builds the debug APK with the production
  API base so the artifact can use weather and photo ID.
- Android now targets API 36 (Android 16), which Google Play requires for
  new releases, and the build tooling was updated to match. Native debug
  symbols are switched on for the release bundle.

## 0.5.0 — 2026-11-14

Built for day-to-day use across a phone and a PC.

- **Everything now syncs between devices.** Care history (waterings, feeds,
  repots...), growth-journal photos, notes and comments, and your pets and
  fertiliser settings now sync both ways on web and Android. Before, only the
  plant list synced from the web, and the Android app never downloaded
  anything. Journal images are stored apart from entries so a journal list
  never downloads every photo. Offline edits queue and send when you're back.
- **Seasons follow your hemisphere.** Seasons were computed for the northern
  hemisphere only, so a Cape Town spring was treated as autumn (wrong feeding
  advice, wrong outdoor dormancy). Now derived from your saved location.
- **Pot size and type shape the plan.** Small pots dry faster, large and
  self-watering pots slower, moisture-holding soil slower. The "how much"
  amount is sized to the pot (about a fifth of its volume) instead of a fixed
  species number. Plants growing in a glass of water get a weekly
  "refresh water" reminder instead of a watering schedule.
- **Repot logs the new pot size** and re-plans watering.
- **Your fertiliser:** set the product and label dose once (You → Your
  fertiliser) and every plant's feeding plan says exactly how much to mix,
  at half strength for light feeders.
- **Feeding due list on Home** during the growing season, next to watering.
- **Check health** on any journal photo, and the Plant Doctor can save a
  checked photo with its verdict into a plant's journal.
- **Web Add Plant asks when it was last watered and fed** (Android already
  did), reuses the first photo for identification instead of asking for a
  second one, and starts the journal with that photo.
- Fixed: care history was ordered by random id instead of date, so "last
  watered" could be wrong; logging a prune or rotate reset the watering
  schedule; deleting a watering didn't re-plan; backdated waterings used the
  UTC date; text like `·` and `{'°'}C` showed up literally on several
  screens; deleting a plant left its journal behind; plant deletion had no
  confirmation; "Add your first plant" showed when you already had plants.
- Fixed: care events never reached the cloud (an undefined field was
  rejected by Firestore), and Android never flushed its offline queue.
- Signing out now clears the device (after warning about unsynced edits), and
  a different account signing in on the same device starts clean instead of
  inheriting the previous person's plants.
- Web: added "Delete account and data" (Android already had it). Both now
  delete every cloud document the account owns, not just plants.

## 0.4.1 — 2026-08-20

- Fixed a gap in the mandatory-registration gate shipped in 0.4.0: browsers/
  devices that had used Silvae before that release (silent anonymous sign-in)
  kept a lingering anonymous Firebase session, which `onAuthStateChanged`
  treated as "signed in," letting them skip the new sign-up/sign-in screen
  entirely and land straight in onboarding. Anonymous sessions are now
  detected and signed out on load, correctly falling through to the
  mandatory sign-up gate.
- Removed the stale hardcoded Android API hostname. Release builds now require
  the live Vercel API base through `SILVAE_API_BASE`, preventing broken mobile
  deployments when a Vercel project domain changes.
- Updated Vercel, Android release, and project-status documentation to match
  the current 0.4.x architecture.

## 0.4.0 — 2026-08-12

Mandatory accounts, a real native Android app, and a round of security hardening.

- Built out the Android app from an empty UI shell into a working app:
  mandatory account gate, Garden (plant CRUD + the real ported watering-
  schedule engine), the full 400-species Discover catalog + Species Guide,
  Plant Doctor (photo ID via the shared server proxy + the ported symptom
  checklist), weather-aware care with a location settings screen, a photo/
  note growth journal, daily watering-reminder notifications, in-app account
  deletion (Play Store requirement), a real adaptive launcher icon, and a
  signed, R8-minified release build. See `apps/android/RELEASE.md` and
  `apps/android/PLAY_STORE.md`.
- Fixed a real, blocking bug found by actually running the Android app on an
  emulator for the first time: the sign-up/sign-in screen's content was
  taller than the viewport and had no scroll modifier, so the "Create
  account" / "Sign in" button, Google sign-in, and the mode-toggle link were
  completely unreachable — nobody could have registered. Also proactively
  fixed the same missing-scroll pattern in Add Plant and Species Guide.
- Fixed a second on-device-only bug in the same area, caught by user report:
  once the keyboard was up, scrolling stalled partway and still couldn't
  reach the submit button — `imePadding()` alone wasn't enough without
  `android:windowSoftInputMode="adjustResize"` declared on `MainActivity`.
  Both are now set together; scrolling with the keyboard open works
  correctly across sign-up, sign-in, Add Plant, Species Guide, Account, and
  the plant journal's note/comment composers.
- Fixed a serious, previously invisible bug found by testing the signed-in
  screens directly (via a temporary local auth bypass, reverted before this
  was considered done — no account was created or used): `LocationApi`,
  `WeatherApi`, and `IdentifyApi` all made blocking OkHttp calls without
  switching to `Dispatchers.IO`, which throws `NetworkOnMainThreadException`
  on real Android (never triggered by JVM unit tests). The exception was
  getting silently swallowed by `runCatching`, so city search always
  returned zero results, every care schedule silently fell back to
  indoor-default weather instead of real conditions, and photo
  identification always failed — with no visible crash or error to explain
  why. All three now correctly run their network calls on `Dispatchers.IO`.
- Fixed care-action buttons (water/mist/fertilize/prune/rotate/clean) on
  Plant Detail wrapping character-by-character ("fe/rti/li/ze") because six
  buttons didn't fit one row — now a horizontally scrolling row.
- Added first-run onboarding (location + metric/imperial units) shown once
  right after sign-up, before the user ever sees an empty garden — previously
  the app jumped straight to "add a plant" with no context-setting step.
- Added a metric/imperial units preference, applied to watering amounts,
  temperatures, and sizes on the Species Guide (e.g. "3.4 fl oz every 3 days",
  "61–81°F").
- Add Plant now asks when the plant was last watered and fertilized, and uses
  that as the real baseline for the watering/fertilizing schedule and care
  history — previously every new plant was seeded as if it had just been
  watered "now," regardless of reality.
- Add Plant's species-identification step now surfaces the same photo health
  check Plant Doctor shows (healthy / possible issue / disease name), not
  just the species match.
- Fixed a serious bug caught by this exact onboarding test: a brand-new
  account (no settings row in Room yet, the normal state before onboarding)
  got stuck on an infinite loading spinner and never reached onboarding or
  the app at all. The gate conflated "Room hasn't emitted yet" with "Room
  emitted: no row exists" — both looked like `null`. Fixed with an explicit
  `hasLoadedSettings` signal instead of inferring load state from nullability.

- Accounts are now required before using the app: a new full-screen sign-up /
  sign-in gate (`Welcome`) replaces silent anonymous sign-in as the very first
  screen. Anonymous/guest mode has been removed.
- De-duplicated the location-picker UI (used-my-location / search-a-city /
  manual coordinates) that was copy-pasted between onboarding and account
  settings into one shared `LocationPicker` component.
- Fixed a dead `/setup` link on the Discover page (now points at `/account`).
- Security: closed three Firestore rules gaps that had drifted from the
  documented model (`docs/SILVAE_BLUEPRINT.md` §13.1) — `care_events` reads
  were open to any signed-in user instead of the owner, `summary_stats` was
  client-writable (tamper/quota-cheat risk), and `share_links` allowed
  arbitrary update by any signed-in user instead of just create/delete.
- Security: `/api/share-invite` had no authentication at all — any request
  could impersonate `inviterUid`, forge invites for any plant, and push
  notifications to arbitrary registered emails. Now requires and verifies a
  Firebase ID token, and checks the caller actually owns the plant.
- Security: `/api/identify` had no authentication, so an anonymous script
  could drain the shared Plant.id/PlantNet daily quota. Now requires a signed-
  in account, matching the app's own mandatory-registration requirement.

## 0.3.0 — 2026-08-09

Social, synced, and location-aware: the first release built on offline-first cloud
sync with anonymous Google sign-in.

- First-run onboarding flow and login prompts.
- Journal photos with captions and comments, a before/after slider, a gallery
  lightbox, and using a photo as the plant avatar.
- Offline-first cloud sync: queued writes, newest-wins conflict resolution, and
  multi-device consistency via Firebase.
- Location-aware care: regional fit engine powers placement recommendations and
  species care guides at `/species/:slug`.
- Route-level code splitting for a faster first paint.
- Bumped web, server, and Android app versions (0.3.0, versionCode 3).

## 0.2.0 — 2026-08-01

First release candidate for Silvae’s web MVP and Android shell.

- Warm, accessible plant-care visual system across web and Android.
- Thumb-friendly web navigation and a guided three-step plant setup flow.
- Local-first plant photos, editable profiles, care actions, and diary timeline.
- Upgraded web/server dependencies and added automated dependency update checks.
- Restored Gradle wrapper files and added a signed Android App Bundle / Google
  Play internal-track release workflow.

## 0.1.0

Initial prototype: shared care engine, 400-species offline catalog, web PWA,
serverless identification/weather wiring, and Android Compose scaffold.
