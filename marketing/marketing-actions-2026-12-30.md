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

## Still to do (needs accounts or a real phone)

- Post the launch kit copy to Product Hunt, r/AndroidApps, r/SideProject and LinkedIn in the next 7
  days (copy in `marketing/launch-kit.md`).
- Real-device Silvae Plus purchase test with the licence-tester account.
