# Silvae growth playbook (30 December 2026)

Where Silvae is: 0.6.0 live with Silvae Plus; about 8 installs and 3-4 active devices in the first 10
days, no paid spend, no marketing yet. The job now is distribution, not features. This playbook
ranks the channels that fit a free-core plant care app and gives a 30-day plan.

## What the category shows

- **PictureThis** ($39.99/year, millions of users) wins on photo identification and store
  screenshots that show the result instantly. Its reviews complain about the trial billing, which
  is a trust opening for us: our free plan has no trial trap, and Silvae Plus is clearly optional.
- **Planta** (230,000 paying subscribers, $36 to $48/year) gives free watering reminders and sells
  photo ID, care beyond watering, and plant health. It also sells to plant shops with branded QR
  shelf cards. This is the closest model to Silvae's free core + optional Plus.
- **Greg** and **PlantIn** grow through social content: short videos of real plant rescues, plant
  parent memes, and strong community presence.
- **PlantNet** is free and academic, which is why many people use it for ID and something else for
  care. Our edge is the combination: ID + adaptive care plan + journal, no ads.

## Channels ranked by expected return

1. **SEO on species and problems (highest long-term ROI).**
   People search "monstera yellow leaves", "snake plant watering", "are pothos toxic to cats"
   millions of times a month. Silvae already has 400 species care guides on silvae.vercel.app, but
   they are rendered client-side in a SPA, so Google barely indexes them.
   Action: static guides on astraiva.app (indexable HTML, schema, sitemap). Start with the
   highest-volume houseplants and problems, then expand. Every guide should end with a clear link
   to the free web app and the Play listing.
2. **YouTube Shorts and Instagram Reels / TikTok.**
   Plant content is visual and evergreen. One 20 to 30 second clip per day beats occasional big
   posts. Format that works: "POV: your monstera has yellow leaves" -> show the checklist -> show
   the fix -> soft CTA. No audio from other creators (use original voiceover or captions), no
   misleading before/after.
3. **Reddit and niche communities (free, needs care).**
   r/houseplants (1M+), r/IndoorGarden, r/plantclinic, r/AndroidApps, r/androidapps, r/SideProject,
   r/InternetIsBeautiful. Join first, answer real questions for a week, then share when relevant.
   Rules differ: r/AndroidApps allows self-promo in a weekly thread; r/SideProject allows launch
   posts; r/houseplants is strict about promo, so answer and let people click your profile.
4. **Promo codes for micro-creators and plant shops.**
   Silvae Plus lifetime codes let a creator or shop owner try Plus for free with no review ask.
   Send one code per person, never a public list.
5. **Plant shop and nursery partnerships (local SA first).**
   A monthly QR card for a Johannesburg nursery is cheaper than any ad and reaches people holding a
   plant they just bought. What to offer: a printed card "Free care plan for the plant in your hand",
   a QR to the Play listing, and a creator code for the shop. Start with 5 shops in Johannesburg,
   Cape Town and Pretoria, then the rest of the country.
6. **Free web tools on astraiva.app.**
   Small no-upload tools rank well and convert. Ideas tied to Silvae:
   `pet-safe plant checker` (search all 400 species by name, cat/dog toxicity), `watering schedule
   calculator` (pot, season and species -> days). Same pattern as our photo size checker and
   compressor for SnapSquish.
7. **Product Hunt and launch directories (one-off spike, not a channel).**
   Good for links and early feedback, not sustained installs. Launch on a Tuesday or Wednesday.
   Directories: Peerlist, TinyLaunch, OpenHunts, LaunchWren, SideProjectors, SaaSHub (free only).

## 30-day plan (Jan 2027)

### Week 1: fix the funnel and start measuring

- Update Play listing to the 0.6.1 framed screenshots (done in this batch) and keep the title
  "Silvae: Plant Care & ID".
- Ask users to rate after the second watering or first photo ID (Play In-App Review API later).
- Set up a simple analytics plan that respects no-ads/no-tracking: count Play click-throughs on
  astraiva.app (consent-gated GA4 event already exists for SnapSquish; add the Silvae page links).
- Publish 3 YouTube Shorts (or repost to Reels and TikTok) from the screens:
  1. "Never forget a watering again" (care plan)
  2. "What's wrong with my plant?" (Plant Doctor)
  3. "400 plants and which are safe for cats and dogs" (Discover)
- Write 2 static guides on astraiva.app (see seo-keywords doc).

### Week 2: guides and communities

- Publish 4 more guides: overwatering signs, yellow leaves, snake plant care, pet safe plants.
- Post the showcase to r/AndroidApps, r/androidapps and r/SideProject (link to Play; Play link only
  in subs that block astraiva.app).
- Answer 10 questions per week in r/plantclinic and r/houseplants with real advice.
- E-mail 10 South African plant influencers or creators offering one lifetime code each.
- Message 5 independent plant shops about the QR card.

### Week 3: tools and outreach

- Ship the Pet-Safe Plant Checker tool on astraiva.app using the 400-species data.
- Create promo codes for `silvae_plus_lifetime` (Play Console > Monetise > Promo codes) and start
  sending them one per person.
- Contact 10 creators and 5 plant shops in South Africa; track replies in a simple sheet.
- Post a build-in-public update on X/LinkedIn with real numbers.

### Week 4: review and double down

- Compare installs by source (Play Console acquisition report and website UTM links) and keep only
  the top 2 channels.
- Ship the changes with the best feedback: onboarding clarity, reminder timing, guide topics.
- Plan next month's 8 guides around search terms that got impressions.

## Product changes that would help growth most

1. **Prerender species pages for SEO.** The web app is an SPA, so /species/* is not well indexed.
   Static or SSG pages for the 400 species with schema would be the biggest long-term win.
2. **Smarter paywall moment.** Show the Silvae Plus screen right when the 5 free IDs run out (already
   done) and mention it once after the first successful ID, not before.
3. **Shareable before/after card.** Plant people post growth photos; a small branded card makes the
   journal shareable.
4. **Review prompt** after a positive moment (after a healthy photo ID or logging a second care
   action).

## Measurement to add (privacy-friendly)

- Play Console: acquisition by source, store listing visitors -> installs.
- Website: GA4 consent-gated, Play click events.
- In-app: counts of photo IDs per user, Plus screen opens, upgrades. No tracking SDK, no ad ID.

## Things to avoid

- Paid installs, incentivised reviews, upvote services (Play policy and reputation).
- Claiming "AI" unless it really is a model. Plant Doctor's checklist is a rule engine and that is
  a feature: it works offline.
- Promising "free forever" on paid-API features. Our copy says "free core", which stays honest.
