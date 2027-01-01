# Silvae marketing actions - 30 December 2026

No em dashes in copy. No paid promotion, no upvote services, no review incentives.

## App hardening and release

| Change | Status |
|---|---|
| 0.6.1 (versionCode 12): coarse location only, remote plant cascade delete, Plus Store-unavailable message, PlusRules tests | Built and QA-tested; tag `v0.6.1` pushed (see docs/QA_REPORT_0.6.1.md) |
| Play Console Location permissions declaration for the 0.6.0 bundle | Cleared: after removing ACCESS_FINE_LOCATION in 0.6.1 and adding the 0.6.1 bundle to the production release, App content shows "You've caught up with everything" (no tasks need attention); new bundles no longer request precise location |
| Play Store listing screenshots | 6 new framed 1080x1920 screenshots generated from real 0.6.1 screens (`apps/android/store-assets/marketing-v0.6.1/`) and uploaded |

## Website (astraiva.app)

| Change | Status |
|---|---|
| New Silvae hero images from 0.6.1 screens (`silvae-garden-2026.jpg`, `silvae-doctor-2026.jpg`, `silvae-discover-2026.jpg`) | Added to assets and product page |
| Product page updated (0.6.1, Silvae Plus, screenshot alt text, schema) | Live after push |
| Guide: How often to water houseplants (`guides/how-often-to-water-houseplants.html`) | Added with FAQ + Breadcrumb + Article schema |
| Free tool: Pet-Safe Plant Checker (`tools/pet-safe-plants.html`) | Added: search 400 species, cat/dog toxicity, no upload, no account |
| Sitemap and home page cards | Updated |

## Play Console

- 0.6.1 release notes: see `apps/android/store-assets/text/whats_new.txt` (292 chars).
- Video field: not updated (no Silvae video published yet).
- Promo codes: 50 one-time codes for `silvae_plus_lifetime` created (promotion "Silvae Plus Lifetime launch codes", ID 132035040), redeemable 31 Dec 2026 10:27 to 28 Feb 2027 23:00. The CSV is kept outside the repo at `C:\Users\Tushant\Documents\Astraiva\promo-codes\silvae-plus-lifetime-launch-2026-12-31.csv`. Never paste the full list in public; share one code per person.
- 0.6.1 (versionCode 12) production release and new store screenshots submitted for review on 30 Dec 2026.
- Demo Short published on @AstraivaApps: "Water the right plant on the right day #shorts"
  (https://youtube.com/shorts/be0XpC5yNSY, 26 s, 1080x1920, built by `scripts/make_demo_video_silvae.py`
  from the real 0.6.1 screens). Linked from the Astraiva product page.

## Reddit codes for testers

| Change | Status |
|---|---|
| Posts and comments updated to offer "DM me for a free lifetime code, it's for testing, tell me what breaks, no review needed" | Added to the Reddit, Product Hunt, X, LinkedIn, YouTube and creator outreach copy in `marketing/launch-kit.md` |
| `scripts/reddit_code_bot.py`: watches Reddit chat DMs, chat requests and comment replies for code requests and sends one code per person, with a ledger and status file kept in `Documents/Astraiva/promo-codes` | Running. Scheduled task "Silvae Reddit Code Bot" runs a pass every 5 minutes (baseline 30 Dec 2026 14:15 SAST) |
| Bot notes and how to pause or check it | `marketing/reddit-code-bot.md` |

## Afternoon update: Product Hunt draft, directories and bot safety

- **Product Hunt draft created**: https://www.producthunt.com/products/silvae (not scheduled yet).
  Tagline "Free plant care with a real plant doctor. No ads." Tags Health & Fitness, Home,
  Productivity. Pricing Free Options. Logo, three 1280x720 gallery images (garden, doctor, discover),
  first comment and tester code offer saved. 10 of 14 setup items done, all 7 required items done.
- **Directories live**:
  - Get Indie Apps: https://getindieapps.com/app/silvae-plant-care-and-id (Education/Lifestyle listing, free).
  - Bentavo: https://bentavo.com/app/android/org.silvae (Lifestyle, free listing; paid Featured skipped).
- **Reddit bot safety fix**: the shared Reddit account made the Silvae bot treat a message about
  LinguaTomo lessons as a Silvae code request (u/AnoncracyHQ, 30 Dec). The code did go out at 14:36 in
  that chat before the fix; the ledger record is marked sent, the code stays used, and the tester said
  they would ignore both codes that reached them by mistake. Verification now checks the code itself
  (commit `cbc4f20`), classifier rejects "no code needed" and "no need" replies, ignores messages about
  other apps (LinguaTomo, Japanese lessons, SnapSquish) in chat unless Silvae or plant words are
  present, and the scheduled task is re-enabled. `python scripts/reddit_code_bot.py --selftest` passes.
- **Anoncracy post live (30 Dec)**: Silvae maker post in a/indiedev on anoncracy.com (small federated
  Reddit alternative): https://anoncracy.com/a/indiedev/comments/fx/silvae_a_free_plant_care_app_with_no_ads_would_love_feedback_on_the_watering_plans
  Asks for feedback on the watering plan and first run, offers a tester code by message. Copy saved in
  `marketing/launch-kit.md`. Check replies and Anoncracy messages when you post.
- **Shared feedback/error log**: `C:\Users\Tushant\Documents\Astraiva\feedback-log.md` (central, with CSV).
- **Pricing check**: current plans are R49/month, R299/year and R599 lifetime in the pricing research.
  Play Console shows local prices including tax (for example ZAR 55.99/month). Competitor check:
  PictureThis $7.99/month or $39.99/year, Planta $7.99 to $9.99/month or $36 to $48/year, Blossom $5.99/month.
  Current prices stay for launch to win first users and reviews. Test R79/R399/R899 later once installs are flowing.
- **Launch ROI playbook shared**: `marketing/launch-roi-playbook-2026-12-30.md`.

## 0.6.2 from tester feedback (30 Dec)

| Change | Status |
|---|---|
| Still moist logs a soil check (`moist_check`) and moves only that plant's reminder to tomorrow; no fake watering | Fixed in 0.6.2 (commit `2b34aee`), tests added |
| Garden cards show "Watered today" or "Checked today, still damp" (and "Refreshed today" for glass pots) | Web and Android |
| Android gets Still moist on due plants and the plant screen, plus a "Why this schedule?" card (pot, soil, light, weather) | Added with parity tests |
| Tester replies closed | `Documents/Astraiva/hq/tester-reports` reports 91f9e90e, e934e0fc; feedback log row added; private issue #9 closed; thanked the tester in Reddit chat. 0.6.2 (versionCode 13) tagged `v0.6.2`, internal upload done, production release submitted for review |
| Content idea from the feedback | Short now live: "Terracotta vs plastic: which pot would you check tomorrow? #shorts" https://youtube.com/shorts/yP6KYATJvOE (28 s, real 0.6.2 screens, generator `scripts/make_two_pots_short.py`). Commented under the Silvae Anoncracy post with the clip and a card preview, and sent the link to the tester in Reddit chat. |
| Comms check (30 Dec evening) | Replied to AnoncracyHQ in Reddit chat and closed report e8bd26c4. Gmail App/Silvae had one new item, a Web3Forms sales pitch from Formerry, no tester feedback. No new comments or messages on the Anoncracy post before our own comment. |
| Testing and feedback loop (30 Dec evening) | Added "Send feedback" in Android You and web Account (opens the email app with version and phone details), docs/TESTERS.md plus README testers section, and `lintDebug` in Android CI. Notes in `marketing/github-testing-resources-2026-12-30.md`, follow-ups as private issues #14 to #18. |
| Tester communities research (30 Dec late) | Checked the old r/AndroidAppTesters thread and current alternatives. For live Silvae: IndieAppCircle (active written-feedback exchange), r/SideProject, r/alphaandbetausers, r/droidappshowcase, r/indiehackers, XDA Testing forum, Indie Hackers, Product Hunt, Show HN, plus plant spots (Threads, Facebook plant groups, r/HouseplantsUK monthly thread). Closed-testing swap platforms and subs skipped. Notes in `marketing/tester-communities-2026-12-30.md`, follow-up issue #19. |
| Resource list + real use (30 Dec, late) | Master list in `Documents/Astraiva/resources.md` (GitHub marketing, GitHub testing, tester communities, launch sites, status and evidence). Used it the same night: |
| IndieAppCircle live | Account for astraiva.apps@gmail.com created. Silvae listed on the free path (5 credit reward, 5 min, Web + Android, Lifestyle, no sign in needed). Sent 2 real test reports (Postfolio: Carousel Maker, Random Archive); 5 credits held, 10 pending. Silvae is in the return-the-favour rotation for both makers. Credentials in private `accounts.md`. |
| Reddit post scheduled | Automation `Silvae r/SideProject post (31 Dec)` (`aut_2c84faab4001i24wMF7HRyzW6x`) runs 31 Dec 10:00 SAST: r/SideProject post with the two-pot Short and one question. It checks u/jadax first because LinguaTomo posted to r/SideProject today. |
| ASO audit + review mining | `marketing/aso-audit-2026-12-30.md` (appeeky/aso-skills checklist, about 50/100, ready text changes for title, short and full description) and `marketing/review-mining-2026-12-30.md` (google-play-scraper, 1 to 3 star reviews of 5 plant apps: price/trial 39 to 56%, watering 6 to 21%, sync/offline gap). Play Console was on the wrong Google account, so listing text changes are not published yet. |
| GitHub topics | Silvae repo topics updated: added indoor-plants, offline-first, plant-watering and kept android, firebase, gardening, houseplants, jetpack-compose, kotlin, mobile-app, plant-care, plant-identifier, pwa, react, typescript. |
| Tests from GitHub testing list | Android: Robolectric Compose UI tests added (issue #14, 6 new tests, 36 total, debug APK builds). Web: Playwright offline smoke test and Lighthouse PWA check added (issues #16, #17), PNG 192/512 and maskable icons added, AddPlant now invalidates so new plants show on Home, build with no Firebase config is true local-only. CI has a new web-pwa job. |
| First IndieAppCircle feedback (30 Dec late) | Tester liked the plan and Why this schedule for a Monstera in a 15 cm plastic pot in Sao Paulo (water in 2 days, about 180 ml). Two confusions: the web asked for an account although the listing said no sign in needed, and Still moist moved watering to tomorrow instead of the day after. Fixed on web in `d02848c`: the sign-in screen has "Try it without an account" (local only, sign in later to sync), and Still moist now adds one day to whichever is later, the check or the planned date, so due or overdue goes to tomorrow and a plant due in 2 days moves to 3 days. Helper line on Home and Plant detail. Android parity in the same commit for the next build. 40 web tests and e2e pass, 36 Android unit tests pass, live web checked. Feedback approved and replied on IndieAppCircle; Silvae paused there until another test or top up. |
| IndieAppCircle credits (30 Dec late) | After approving feedback (5 credits), balance hit 0 and Silvae paused from the feed. Tested MercyDeck (web card game, no signup) with specific feedback on first load and two overlapping tutorial overlays. Now 3 tests sent total, 15 credits pending, 0 available. Policy in `hq/platform-credits-playbook.md`: keep 10+ credits, never approve down to 0, test 1 or 2 easy no-signup web apps when under 10. Automations: 31 Dec 09:00 check (`aut_2c8e83ab5001cEjT9zmvxYOTN0`) and weekly Mondays 09:00 for 8 weeks (`aut_2c8e83abe0013DtOF1DyDad7eN`). |
| AnoncracyHQ feedback on clip and wording (30 Dec to 31 Dec) | Tester picked the plastic pot and said "Water tomorrow" made him think he should water even if still damp, suggested "Check tomorrow" / "Check soil tomorrow", and said the pots swapped order between home and reveal (plastic top then terracotta). Fixed in `641492a`: after a Still moist check the next reminder now says "Check soil tomorrow" on cards, plant detail and Android (plus notifications), with "Check ... soil. Water only if it's dry." Re-cut the Short with terracotta first and plastic second throughout. Then caught a wrong reveal caption that said "Check the terracotta soil tomorrow": fixed to "Check the plastic pot tomorrow. It is still damp today. Terracotta dries faster, but it was watered today." New Short https://youtube.com/shorts/2iWwv-58RTQ (v3), previous NM2T1bPWyak private, first cut yP6KYATJvOE unlisted for comparison. Edited the Anoncracy comment, replied in Reddit chat and said yes to sharing with the Reddit host. |
| IndieAppCircle feedback 2 (30 Dec late) | Tester liked tracking feeding and fertiliser, but could not add custom plant types (list looked like 20), saw broken-looking buttons and a red location message that persisted through onboarding, wanted location autocomplete, and wanted feeding-only tracking for automated watering. Fixed on web in `d14e6e7`: custom plant option with a simple 7-day plan and full 400-plant search hint; fixed text-link button styling and red location confirmation (now green, first step only); location autocomplete while typing; Add a plant option "Skip watering reminders (I water it automatically)" which skips last watered and shows Feeding only with watering actions hidden, editable later. 43 web unit tests, 2 Playwright offline tests, 37 Android unit tests pass. Feedback approved and replied on IndieAppCircle (balance 55 credits, buffer intact); issue #21. |
| Custom plant base schedule (31 Dec) | Custom plants now ask for usual watering days (1 to 60), feeding days (1 to 120) and feeding strength (gentle, standard, hungry) when added, and those can be edited later in Edit plant. The values are encoded in the custom plant slug and read by the web app and Android; pot type, pot size, soil, weather, season and growth modifiers still apply on top. 45 web unit tests, 2 Playwright offline tests, 37 Android unit tests pass. Live verified: 21 water days gives Water in 21 days; 45 feed days gives Every 45 days, NPK 6-3-3, standard appetite. |
| Two-pot clip caption catch (31 Dec) | AnoncracyHQ checked the new clip and caught the reveal caption around 20 seconds saying "Check the terracotta soil tomorrow" when the terracotta was watered today and the plastic pot was the one still damp and due for a soil check. Fixed caption to "Check the plastic pot tomorrow" with "It is still damp today. Terracotta dries faster, but it was watered today." New Short https://youtube.com/shorts/2iWwv-58RTQ; v2 NM2T1bPWyak private; v1 yP6KYATJvOE unlisted for comparison. Edited Anoncracy comment and replied in Reddit chat. Quality checklist added at hq/quality-checklist.md and 30-minute comms watch automation created. |

## Still to do (needs accounts or a real phone)

- Post the launch kit copy to r/AndroidApps, r/SideProject and LinkedIn in the next 7 days (copy in
  `marketing/launch-kit.md`). Product Hunt draft is ready; schedule it when the video and a small warm
  audience are ready.
- Real-device Silvae Plus purchase test with the licence-tester account.
| IndieAppCircle morning check (31 Dec) | 85 credits available, 17 pending, 4 tests sent, Silvae live and not paused, no new feedback waiting. MercyDeck test approved (+5). Buffer healthy, no extra tests needed. |
| Comms automater, codes and pricing check (31 Dec) | Replaced the 30-minute comms watch and weekly IndieAppCircle job with one twice-daily routine (09:00 and 19:00 SAST) covering Reddit, Anoncracy, Gmail App/Silvae, IndieAppCircle, YouTube and live posts; routine in `hq/comms-routine.md`. Fixed Silvae code bot to ignore *ModTeam* and automod accounts after a mod removal comment was misread as a request; one code voided (2 used, 48 left), incident logged. Verified Play Console: Silvae Plus active, subscription `silvae_plus` monthly/yearly (175 countries), lifetime `silvae_plus_lifetime` buy option (174 countries), ZA R55.99 / R344.99 / R689.99 incl VAT, US 2.79 / 16.99 / 33.99, promo 0/50 redeemed. Web 45 tests, 2 Playwright tests, Android 37 tests pass. |
| Schedule cleanup (31 Dec) | All three Reddit code bots now run twice a day at 08:50 and 18:50 SAST. Tester reports run 08:45 and 18:45, comms check 09:00 and 19:00. SnapSquish bot runs direct pythonw (no cmd window) and vault backup runs silent pythonw. Removed frequent bot runs to stop browser and console popups. |

| r/SideProject Silvae post (31 Dec) | Posted from u/jadax: https://www.reddit.com/r/SideProject/comments/1yxyokb/silvae_free_plant_care_with_no_ads_based_on_your/ . Live, not removed, 0 comments on first check. Used updated two-pot Short https://youtube.com/shorts/2iWwv-58RTQ, web and Play links, DM-only tester code offer, no em dashes. |
| r/SideProject post check (31 Dec 17:10) | Silvae post live with 133 views and 0 comments, not removed. Comment check automation still scheduled at 12:30 SAST and the twice-daily sweep keeps watching. No reply needed yet. |
| IndieAppCircle traction and feedback 3 (31 Dec 17:00) | 82 credits, 10 pending, 4 tests sent; Silvae taking tests at #121 of 465 (page 7, top 27%), seen by 6 members in 30 days, 1 page visit, 3 tests 3 approved. New feedback on Silvae: app is functional and clear, but the pot width field needs a picture showing where to measure, and the design felt AI generated with a wish for real plant photos and a story. Fixed the measuring guide in commit a9363ee: web Add plant now shows an SVG diagram measuring across the top opening rim to rim plus typical pot sizes, live and verified in the deployed AddPlant bundle; Android has the same helper text in AddPlantScreen, compiles, 37 unit tests pass. Web 45 unit tests and 2 Playwright tests pass. Replied on the feedback page and corrected a crossed reply with the LinguaTomo card. Design ideas (real plant photos, story) queued for the next design pass. |
| More tester platforms and review sites (31 Dec) | Researched and checked more exchanges, review sites and launch lists (details in Documents/Astraiva/research/testing-platforms-2026-12-31.md and resources.md section F). Actioned: signed up on AppSwap and tested POL (polapp.net) on desktop and 390px mobile; report R-82288 sent with 3 issues (contact info behind login wall, grey letterboxed listing images, mobile install banner covering cards), awaiting owner confirmation for 1 credit. Submitted Silvae request id 72 on AppSwap (Web app, https://silvae.vercel.app, focus first-run, core task and clarity); under review before the tester queue, balance 0. Submitted Silvae to Hand Daily Reviews via their free /submit/ form (confirmation: "Thanks, we got it. If we pick your app we'll email you."). Queued: TestMyBuild (LinguaTomo draft already open on the Astraiva account; Silvae next after credits), MakrBase (Google sign-in), TestSwap (needs X login). Watch: CanaryLaunch (site timed out), FeedbackQueue, TesterBuddy. Skip: TesterSwap (store review rewards), closed-testing swaps, Testbay (paid rewards). |
| Comms sweep 19:00 (31 Dec) | Ran twice-daily check: local tester reports 0 open, code bots clean (Silvae and SnapSquish 18:50 passes sent 0; 49 codes free each by status). No new comments on r/SideProject posts, Anoncracy posts, Product Hunt or GitHub issues; no unresponded YouTube comments. IndieAppCircle 82 credits, 10 pending, nothing waiting to approve. Play Console promo codes 0/50 redeemed on both Silvae and SnapSquish. AppSwap company account: Silvae Queue #2 and LinguaTomo Queue #3 waiting for reviewers, 0 credits; POL report auto-confirmed and its credit went to LinguaTomo request 73; no chats or new feedback. AppTesters: replied in a feedback thread to a maker question about the Pulse timer, saying pause and skip controls were not obvious. No new Hand Daily, MakrBase or TestMyBuild replies. |
| Testing communities and tracker (31 Dec) | Added a single Silvae testing tracker (Documents/Astraiva/silvae-testing-tracker.md) covering live threads, queued posts, feedback and fixes, and tester codes; linked from resources.md and the twice-daily routine. Added r/TestMyApp (queued next Reddit slot with a context-first draft), r/AndroidAppTesters (queued after a rules check) and Tester Streak (queued, live Android peer notes). Marked r/TestersCommunity, r/AndroidClosedTesting and Get12Testers as future-new-app only since Silvae is live; skipped closed-testing swaps and paid options. Community style set: share context first, ask one specific question, let people opt in, keep the window short and post updates; no "looking for testers" lead-ins, no em dashes or AI wording. Codes tracked in the tracker and ledger: 49 of 50 Silvae Reddit codes free, 1 valid code sent, Play promo 0/50 redeemed. |

| Comms sweep 09:00 (1 Jan 2027) | Checked Reddit posts, comments and chat, Anoncracy posts and messages, YouTube Studio, Product Hunt, GitHub, company Gmail, IndieAppCircle, AppSwap, AppTesters, BetaLoop, Makers Wall, Uneed and Play Console. Replied from the company account: AppSwap support (no account move needed, personal account already scheduled for deletion), an AppTesters maker follow-up on the Pulse timer (countdown easy to read, pace fine, pause and skip controls should be clearer), Uneed (free waiting line only if eligible, no paid option), and a SnapSquish tester test case about showing dimension and KB checks separately on the result screen (feature request logged, not built yet). Silvae r/TestMyApp post not sent at 09:00 because the Silvae r/SideProject post was still inside the 24-hour Reddit window; queued for the 19:00 sweep. Play promo codes 0/50 redeemed on Silvae and 0/50 on SnapSquish. IndieAppCircle 82 credits, 10 pending, no new feedback. AppSwap Silvae Queue #2 and LinguaTomo Queue #3, 0 credits. Browser bridge fixed after the 08:50 bot failure; no codes missed. |
