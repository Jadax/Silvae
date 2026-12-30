# Silvae 0.6.2 QA report (30 December 2026)

Focus: tester feedback about "Still moist" and the two-pot comparison (one terracotta, one
plastic) from a Threads post by @igorwritingcode.

## Feedback turned into work

1. "Still moist" should act on one plant only and give a reminder tomorrow. Before this,
   web pushed the next reminder by 30% of the interval (about 2 days for a 7-day plant)
   and logged nothing, so the plant's diary and card could not tell a check from a
   watering. Android had no Still moist action at all.
2. After watering one pot and checking the other, the two plants should clearly read
   "Watered today" and "Checked today, still damp".
3. Comparing two pots of the same plant should make the pot setting's effect visible.

## Changes

- New care event `moist_check` in core, web and Android (including cloud sync allow list).
- Web: Still moist logs `moist_check` at the tap time and sets only that plant's next
  reminder to tomorrow. `rescheduleWater` now honours the latest of watering and check.
  Home garden cards show "Watered today" / "Refreshed today" / "Checked today, still damp".
  Care history shows "Checked, still damp" and can log still moist from the plant screen.
- Android: Still moist button on due plants in the garden list and on the plant screen.
  Garden cards show the same today notes. History label and delete text read naturally.
  New "Why this schedule?" card shows the interval, each modifier (terracotta, pot size,
  soil, light, weather) and the finger-check hint. Replanning after a check, watering or
  delete follows the same rule as web.
- Tests added: web 3, Android 4 (still moist reminder, reschedule after check, today
  notes, labels, terracotta vs plastic interval).

## Checks run

| Check | Result |
|---|---|
| `pnpm typecheck` | pass |
| `pnpm test` | core 32 pass, server 10 pass, web 38 pass (4 files) |
| `pnpm data:validate` | pass (400 species, 8 disease rules) |
| `pnpm --filter @silvae/web build` | pass (PWA output generated) |
| Android `:app:testDebugUnitTest` | 30 tests, 0 failures (PlusRules 5, CareSchedule 6, MoistCheck 4, SeasonAndPot 4, SpeciesMatch 5, DoctorRules 6) |
| Android `:app:lintDebug` | pass, 0 errors, 30 warnings, 1 hint |
| Android `:app:assembleDebug` | pass |
| Android launcher smoke on emulator | not re-run this pass (shared emulator was busy with another app) |

## Release notes

`apps/android/store-assets/text/whats_new.txt` updated for 0.6.2 (341 chars).
Versions: 0.6.2, Android versionCode 13.
