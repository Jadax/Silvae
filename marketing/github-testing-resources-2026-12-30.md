# Testing and tester-recruitment resources worth using (30 December 2026)

Notes from the GitHub testing links shared for review. Full analysis with stars, licences and
sources: `C:\Users\Tushant\Documents\Astraiva\research\github-testing-resources-2026-12-30.md`
(also in the company Drive under `Astraiva/research`).

## What was worth keeping

- **In-app feedback link** (done in 0.6.2 follow-up): Android You > Send feedback and web Account
  > Send feedback open the email app to astraiva.apps@gmail.com with the app version, phone model
  and Android version filled in. No SDK, no tracking.
- **`android/testing-samples` and `android/android-test`**: useful as references for runner and
  Compose test setup. Use the released artifacts (`ui-test-junit4`, `ui-test-manifest`,
  `androidx.test.ext:junit`), not the old Java/Espresso samples.
- **Robolectric + Compose UI tests**: run Compose screen tests on the JVM inside the existing
  `testDebugUnitTest` CI job. No emulator needed.
- **Roborazzi** (Apache-2.0, active, 1.1k stars): screenshot regression for 5-6 Compose states on
  the JVM, baselines committed, `verifyRoborazziDebug` in CI.
- **CI hardening**: `lintDebug` is now in the Android CI job. Next: `assembleDebugAndroidTest`
  plus one emulator onboarding smoke test on main or nightly (`reactivecircus/android-emulator-runner`).
- **Playwright offline smoke test for the web PWA**: build with `VITE_FIREBASE_CONFIG` unset, add
  a plant, tap Still moist, go offline, reload, confirm the plant is still there. The app works
  fully offline without Firebase, so this is cheap and covers the real promise.
- **Lighthouse CI**: check PWA installability and performance against the preview build. Check
  whether the manifest needs PNG 192 and 512 icons alongside the SVG.
- **Capped AI exploratory pass per major release**: `pierridotite/mobile-agent-testers` (MIT,
  GitHub Actions, persona agents on emulators, about $0.14 to $0.27 per Android phone) or
  `takahirom/arbigent` (Apache-2.0, local desktop or CLI, own API key or Ollama). Non-blocking,
  QA account only, budget under $1. Convert confirmed findings into issues or deterministic tests.
- **Tester recruitment**: a repeatable 10-minute script is now in `docs/TESTERS.md` and linked
  from the README. Ask past testers again after each release, use Reddit self-promo or feedback
  threads where rules allow, Anoncracy for real changes, Threads and plant micro-creators, and
  plant shops. Collect details privately, one code per person, no review asks.
- **`FossifyOrg` discussion and XDA closed-testing groups**: useful lesson, not a channel.
  Closed-testing swap crews trade installs and usage data, not product feedback. Silvae is past
  closed testing (already in production), so skip them.

## What to skip

- Closed-testing swap crews and TestTrack style crews (built for Play's 12-in-14 rule, share
  usage records and screenshots with a third party).
- `testers-wanted`, `assessment-platform`, `android-app-test-automation` topics: mostly empty,
  edtech or irrelevant.
- Paid or cloud QA (noqa, finalrun, LambdaTest samples), heavy enterprise frameworks
  (optics-framework, cerberus-core), GPL self-hosted platforms, and AI test agents as required
  CI gates. Arbigent and mobile-agent-testers are exploratory tools, not release gates.
- `tapflow`: good project but the Android agent needs macOS, so not for this Windows machine.

## Tracked follow-ups

Private issues in `github.com/Jadax/astraiva-hq`: #14 Compose UI tests with Robolectric,
#15 Roborazzi screenshot tests, #16 Playwright offline smoke, #17 Lighthouse CI,
#18 trial mobile-agent-testers or Arbigent once per major release.
