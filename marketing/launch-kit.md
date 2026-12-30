# Silvae launch kit (30 December 2026)

Ready-to-post copy for Silvae, the plant care app with a free core and optional Silvae Plus.
No em dashes. No paid promotion, no upvote services, no review incentives.

## The one-liner

> Free plant care that adapts to your pot, soil, weather and season. Identify plants from a photo, get
> watering and feeding plans, keep a growth journal. No ads, no data selling.

Play listing: https://play.google.com/store/apps/details?id=org.silvae
Web app: https://silvae.vercel.app
Product page: https://astraiva.app/apps/silvae.html
GitHub: https://github.com/Jadax/Silvae

## The honest free vs Plus story

- Free: every care feature (watering and feeding plans, care history, 400-species library, growth
  journal, Plant Doctor symptom checklist, reminders, weather) plus **5 photo IDs a month**.
  Cached results for a photo you already checked are free.
- Silvae Plus (optional, Google Play): unlimited photo IDs and photo health checks. Monthly, yearly
  or one-time lifetime. Prices are set by Google Play for each country (base R49/month, R299/year,
  R599 lifetime in South Africa).
- Never: ads, selling data, subscription for basic care.

## 50 lifetime codes for testers

There are 50 one-time codes for Silvae Plus Lifetime. Their only job is to get Plus into the hands of
people who will try it and say what broke. One code per person. Never ask for a review in exchange.

The line to use when it fits the room (Reddit posts, Product Hunt comment, X, DMs):

> If you want to try Plus, DM me and I'll send a free lifetime code while they last. It's a test
> code, so just tell me if something breaks. No review needed.

Rules that keep this clean:

- Only offer a code where the community allows it. In help-first subs like r/houseplants and
  r/plantclinic, answer the question and leave the code offer out.
- Say "test code" and mean it. Ask what broke or felt off; never ask for stars, upvotes or posts.
- Codes are redeemable from 31 December 2026 10:27 to 28 February 2027 23:00 SAST. Once redeemed the
  lifetime unlock stays. If someone asks after the deadline or the 50 run out, say so plainly.
- The Reddit side is automated: `scripts/reddit_code_bot.py` watches DMs, chat requests and comment
  replies for code requests and sends one code per person using the wording in
  `marketing/reddit-code-bot.md`. Never paste the code CSV anywhere public.

How a tester redeems a code: Google Play Store app, profile picture, Payments and subscriptions,
Redeem code. Or start the lifetime purchase in Silvae and tap Redeem code on the Google Play payment
screen. The code unlocks unlimited photo IDs on the Google account that redeems it.

## Product Hunt

Name: Silvae
Tagline: Free plant care with a real plant doctor. No ads, no data selling.
Topics: Android, Plants, Productivity, Lifestyle, Health
Pricing: Free; freemium (Silvae Plus optional)

First comment:

> Hi Product Hunt. I built Silvae after killing one too many plants with a generic "water weekly"
> schedule.
>
> What it does:
> - Care plans that adapt to pot size, pot type, soil, season and the real weather at your location.
>   A 20 cm terracotta pot dries out much faster than a plastic one. Your plants get a date and an amount
>   (e.g. "Water in 5 days, about 420 ml").
> - Plant Doctor: identify a plant from a photo against a 400-species library with care guides, plus
>   a symptom checklist for yellow leaves, root rot, pests and more.
> - Growth journal: photos and notes over time, before and after, avatar picker.
> - Gentle reminders. No streaks, no guilt.
>
> The core app is free, with no ads and no data selling. Free accounts get 5 photo IDs a month.
> Photo IDs cost real money upstream, so Silvae Plus (optional) makes them unlimited: monthly, yearly
> or a one-time lifetime plan.
>
> Android and web, same account, syncs both ways (works offline and catches up when you reconnect).
> Built solo in South Africa. I'd love feedback on the care engine and on what to add next.
>
> One more thing: I have 50 free lifetime Plus codes for testers. DM me here or on Reddit
> (u/jadax) and I'll send one. Just tell me if something breaks, no review needed.

## Reddit

Read each community's rules before posting. Prefer answering real questions with a link in context
over drive-by promotion. Use the Play link only where a direct link is allowed.

### r/AndroidApps (showcase post)

Title: Silvae: free plant care that actually accounts for pot, soil and weather (no ads, no data selling)

Body:
> I made a plant care app for Android (and web). It builds a watering and feeding schedule from the
> species, pot size and type, soil, hemisphere season and local weather, instead of a fixed weekly
> reminder. It has a 400-species guide, photo identification, a symptom checker for sick plants and
> a growth journal. Everything works offline and syncs between phone and web with a free account.
>
> No ads, no tracking SDKs, no data sold. The core is free; free accounts get 5 photo IDs a month, and
> an optional Plus plan makes them unlimited because the ID API costs money per call.
>
> Play: https://play.google.com/store/apps/details?id=org.silvae
> Web: https://silvae.vercel.app
>
> If you want to test the optional Plus plan, I have 50 free lifetime codes. DM me and I'll send
> one. It's a test code, so just tell me if something breaks. No review needed.
>
> Happy to answer anything about the care engine or the Android build.

### r/houseplants and r/plantclinic (help first)

Do not post raw links. Answer questions with real advice from the care engine and mention the free
symptom checklist or the care guide page only if someone asks what tool to use. When helpful:
"Silvae's plant doctor has a quick checklist for this" with the web link.

### r/SideProject

Title: I built a free plant care app with a real care engine (no ads, no data selling)

Body:
> A few things I learned building Silvae:
> - "Water weekly" is wrong for most plants. Pot size alone can change the interval by 50%.
> - Seasons matter and they are flipped in the southern hemisphere. I'm in Johannesburg, so the
>   first version watered everything wrong in December.
> - Photo ID is the one feature that costs real money per call, so that's the only thing behind the
>   optional Plus plan. Everything else stays free.
>
> Play: link. Web: link. Built with Kotlin + Jetpack Compose, React, Firebase and a Vercel proxy.
> Feedback welcome.
>
> I also have 50 free lifetime Plus codes for testers. DM me and I'll send one. It's a test code,
> so tell me what breaks. No review needed.

## X / Twitter (thread)

1. I built Silvae: free plant care that adapts to your pot, soil, season and local weather. No ads.
   No data selling. Android + web. Play link in the reply.
2. Most plant reminders say "water weekly". A 20 cm terracotta pot and a plastic one can differ by
   almost half. Silvae gives a date and an amount in ml, and explains why the number changed.
3. It also identifies plants from a photo against a 400-species library, and has a symptom checker
   for yellow leaves, root rot, pests and more.
4. Free accounts get 5 photo IDs a month. Photo IDs cost money per call, so an optional Plus plan
   (monthly, yearly or lifetime) makes them unlimited. Every care feature stays free.
5. I've got 50 free lifetime Plus codes for testers. DM me and I'll send one. Tell me what breaks,
   no review needed.
6. Built solo in South Africa. If you kill plants and want to stop, try it:
   https://play.google.com/store/apps/details?id=org.silvae

## LinkedIn

> I've been building Silvae, a plant care app for Android and web.
>
> It's a small answer to a common problem: generic watering reminders kill plants. Silvae builds a
> plan from the species, the pot and soil, the season (correct for the southern hemisphere), and the
> weather where you are. It also identifies plants from a photo, checks symptoms, and keeps a growth
> journal.
>
> The core app is free, with no ads and no data sold. A free account includes 5 photo IDs a month.
> An optional Silvae Plus plan makes photo IDs unlimited.
>
> Built by me with Kotlin, Jetpack Compose, React, Firebase and Vercel. Try it:
> https://play.google.com/store/apps/details?id=org.silvae
>
> If you'd like to try Plus, DM me for a free lifetime code. I have 50 for testers, and I'd just
> like to hear what breaks.

## YouTube Shorts

Channel: @AstraivaApps. Vertical 1080x1920, 20 to 45 seconds, captions burned in.
See `scripts/make_demo_video_silvae.py` for the generator (output in `marketing/demo/`).

Published 30 Dec 2026: "Water the right plant on the right day #shorts"
https://youtube.com/shorts/be0XpC5yNSY (26 s, from the real 0.6.1 screens).

Published 31 Dec 2026: "Terracotta vs plastic: which pot would you check tomorrow? #shorts"
https://youtube.com/shorts/2iWwv-58RTQ (28 s, real screens, terracotta first and plastic second the
whole way through, card says "Check soil tomorrow", reveal says check the plastic pot tomorrow and
why). Earlier cuts: yP6KYATJvOE is unlisted for comparison, NM2T1bPWyak is private. Posted under
the Silvae post on Anoncracy. Built by `scripts/make_two_pots_short.py`.

Next titles:

- "Never forget to water your plants again #shorts"
- "This plant app checks the weather before it reminds you"
- "Plant Doctor: identify a plant and a sick leaf from one photo"
- "Free plant care with no ads: Silvae in 30 seconds"
- "Still damp? Tap Still moist and we'll check again tomorrow"

Description (paste with the Play link first):

> Silvae is free plant care that adapts to pot, soil, season and real weather. Identify a plant
> from a photo, keep a growth journal, and get gentle reminders. No ads, no data selling.
> Free on Google Play: https://play.google.com/store/apps/details?id=org.silvae
> Web: https://silvae.vercel.app
> More: https://astraiva.app/apps/silvae.html
> Want to test Plus? I have 50 free lifetime codes for testers. DM me on Reddit (u/jadax) and I'll
> send one. It's a test code, so tell me what breaks. No review needed.

## App directories and launch sites

Free listings only. Write a unique blurb for each (do not paste the same text everywhere).

- AlternativeTo: list under Planta, PictureThis, PlantNet as an alternative. Blurb: "Free plant
  care with a weather-aware schedule, a 400-species library, photo ID and a growth journal. No ads,
  no data selling. Optional Plus for unlimited photo IDs."
- Product Hunt, Peerlist, TinyLaunch, OpenHunts, LaunchWren, SideProjectors, Fazier, SaaSHub
  (same free accounts used for the studio; do not pay for placements).
- Indie Hackers, r/AndroidApps, r/androidapps, Android Authority app showcases (only where rules
  allow).

### Anoncracy

https://anoncracy.com is a small federated Reddit alternative with elected moderators and a friendly
a/indiedev community (about 15 members). Use the same `jadax` account. It is a feedback channel, not
reach: one honest maker post per project, a real question at the end, no copy-paste from Reddit and no
vote asks. Check the post and `/messages` for replies.

Posted 30 Dec 2026 in a/indiedev:
https://anoncracy.com/a/indiedev/comments/fx/silvae_a_free_plant_care_app_with_no_ads_would_love_feedback_on_the_watering_plans

Title: "Silvae: a free plant care app with no ads, would love feedback on the watering plans"

Body opening: "Hey makers. I posted about my Japanese app earlier, and I also have a plant care app
I've been working on. It's called Silvae and it's free on Android and the web." It then explains the
pot/soil/season/weather watering plan, the 400 species library, Plant Doctor, photo ID (5 free a
month), journal and reminders, says Plus is optional for unlimited photo IDs, asks two specific
questions (does the watering plan make sense, what's confusing on first run), and offers a free
lifetime tester code by message.

## Creator and plant shop outreach

Subject: Free plant care app for your community (no ads, no catch)

Hi [name],

I built Silvae, a free plant care app for Android and web. It gives every plant a watering and
feeding plan based on pot, soil, season and the local weather, plus photo identification and a
plant symptom checker. There are no ads and no data selling.

If it's useful for your followers or customers, here's a free lifetime Plus code to test Plus
yourself: [CODE]. It unlocks unlimited photo IDs. It's a tester code, so I'd love to know what
breaks. No review, post or link is required. If you do share it, the Play link is
https://play.google.com/store/apps/details?id=org.silvae and the page is
https://astraiva.app/apps/silvae.html.

Thanks for looking,
Tushant, Astraiva

Rules: one code per person, never paste the whole list, never ask for a review, never pay for
coverage. The code is a thank-you for testing, not a trade for a post.

## ASO: what the store listing should say

- Title: `Silvae: Plant Care & ID` (23 chars; keeps the brand + the two things people search for)
- Short: `Free plant care with watering reminders, plant doctor and photo ID.` (67/80 chars)
- Keywords to keep naturally in the full description: plant identifier, plant doctor, watering
  reminder, plant care, houseplant, plant journal, pet safe plants, watering schedule.
- Ask for ratings at the right moment later (after the first successful photo ID or after logging a
  second watering), never via incentives.

## What not to do

- No paid installs or incentivised reviews (Play policy).
- No fake scarcity or "AI-powered" claims. Photo ID is a real model, the care engine is deterministic
  rules, and both are described honestly.
- No paid upvote services, no mass DMs, no scraped email lists.
