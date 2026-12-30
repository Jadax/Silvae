"""Generate the Astraiva website guide 'How often should you water houseplants?'.

Reads typical intervals from data/species and writes
D:/Dev/Astraiva Website/guides/how-often-to-water-houseplants.html.

Run: python scripts/make_water_guide.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "species"
SITE = Path(r"D:\Dev\Astraiva Website")
if not SITE.exists():
    SITE = ROOT.parent / "Astraiva Website"
OUT = SITE / "guides" / "how-often-to-water-houseplants.html"

SLUGS = [
    "monstera-deliciosa", "epipremnum-aureum", "dracaena-trifasciata", "zamioculcas-zamiifolia",
    "spathiphyllum-wallisii", "ficus-lyrata", "aloe-vera", "calathea-orbifolia",
    "philodendron-hederaceum", "dracaena-marginata", "crassula-ovata", "ficus-elastica",
    "chlorophytum-comosum", "aglaonema-commutatum",
]

FONT_PRELOAD = """  <link rel="preload" href="../assets/fonts/V8mDoQDjQSkFtoMM3T6r8E7mPbF4Cw.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="../assets/fonts/UcC73FwrK3iLTeHuS_nVMrMxCp50SjIa1ZL7.woff2" as="font" type="font/woff2" crossorigin>"""

HEADER = """  <a class="skip-link" href="#content">Skip to content</a>

  <header class="site-header" id="top">
    <nav class="nav container" aria-label="Primary">
      <a class="brand" href="../index.html" aria-label="Astraiva, home">
        <img class="brand-logo" src="../assets/img/astraiva-logo-black.png" alt="Astraiva" width="164" height="30">
      </a>

      <ul class="nav-links" id="nav-links">
        <li><a href="../index.html#top">Home</a></li>
        <li><a href="../index.html#work">Work</a></li>
        <li><a href="../index.html#tools">Tools</a></li>
        <li><a href="../services.html">Services</a></li>
        <li><a href="../about.html">About</a></li>
        <li><a href="../support.html">Support</a></li>
        <li><a href="../contact.html">Contact</a></li>
      </ul>

      <div class="nav-actions">
        <button class="theme-toggle" id="theme-toggle" type="button" aria-label="Toggle theme" aria-pressed="false">
          <svg class="icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">
            <circle cx="12" cy="12" r="4.5"/>
            <path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5 5l1.4 1.4M17.6 17.6L19 19M19 5l-1.4 1.4M6.4 17.6L5 19"/>
          </svg>
          <svg class="icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M20 13.5A8.5 8.5 0 0 1 10.5 4 7.5 8.5 0 1 0 20 13.5Z"/>
          </svg>
        </button>
        <button class="menu-toggle" id="menu-toggle" type="button" aria-label="Open menu" aria-expanded="false">
          <span></span><span></span>
        </button>
      </div>
    </nav>
  </header>"""

FOOTER = """  <footer class="site-footer">
    <div class="container footer-inner">
      <div class="footer-brand">
        <img class="brand-logo brand-logo-sm" src="../assets/img/astraiva-logo-black.png" alt="Astraiva" width="120" height="22">
      </div>
      <p class="footer-copy">&copy; <span id="year">2026</span> Astraiva. Built by Tushant Sharma. Made by hand, no templates.</p>
      <ul class="footer-links">
        <li><a href="../index.html">Home</a></li>
        <li><a href="../about.html">About</a></li>
        <li><a href="../services.html">Services</a></li>
        <li><a href="../contact.html">Contact</a></li>
        <li><a href="../support.html">Support</a></li>
        <li><a href="https://ko-fi.com/jadax" target="_blank" rel="noopener">Ko-fi</a></li>
        <li><a href="https://www.linkedin.com/company/astraiva-app/" target="_blank" rel="noopener">LinkedIn</a></li>
        <li><a href="../privacy.html">Privacy</a></li>
        <li><a href="../terms.html">Terms</a></li>
      </ul>
    </div>
    <p class="footer-note">Product names referenced belong to their respective owners and are used for identification only.</p>
  </footer>"""


def main():
    rows = []
    for slug in SLUGS:
        p = DATA / f"{slug}.json"
        if not p.exists():
            continue
        s = json.loads(p.read_text(encoding="utf-8"))
        rows.append(s)

    table_rows = "\n".join(
        f'            <tr><td><strong><a href="https://silvae.vercel.app/species/{s["slug"]}">{s["commonNames"][0]}</a></strong><br><em>{s["scientificName"]}</em></td>'
        f'<td>every {int(s["ideal"]["waterIntervalDays"])} days</td>'
        f'<td>{int(s["ideal"]["waterAmountMl"])} ml</td>'
        f'<td>{"Toxic to pets" if s["toxicity"]["pets"] else "Pet-safe"}</td></tr>'
        for s in rows
    )

    title = "How often should you water houseplants? A real schedule"
    desc = ("Watering depends on the species, pot size and type, soil, light, season and your local weather. "
            "See typical intervals for 14 common houseplants and how to check soil before watering.")
    faqs = [
        ("How often should I water my houseplants?",
         "It depends on the plant. Succulents and snake plants often go 10 to 14 days; ferns and calatheas may need water every 3 to 5 days in spring and summer. Check the top 2 to 3 cm of soil first: water when it is dry, wait if it is still damp."),
        ("Is it better to underwater or overwater?",
         "Most houseplants die from overwatering, not underwatering. Roots need air. Water thoroughly when the soil is dry and let the excess drain away. A plant that is a day late is usually fine."),
        ("Why does my plant need water more often in summer?",
         "More daylight and warmth mean faster growth and faster evaporation. In winter, shorter days and cooler rooms slow growth and the soil stays wet longer. A plant that needs water twice a week in July may need it every 10 days in January."),
        ("Why does pot size change how often to water?",
         "A small pot holds less water and dries out quickly. A large pot holds more and stays damp longer. A 10 cm pot can dry out in a few days while a 35 cm floor pot stays moist for over a week. This is why a fixed weekly reminder fails."),
        ("Why use the southern hemisphere season?",
         "Seasons are reversed below the equator. December in Johannesburg is summer, not winter. If an app assumes the northern hemisphere, it will water a Cape Town plant in winter when it should be resting. Silvae uses the latitude saved in your location for the season."),
    ]

    faq_ld = {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs],
    }
    article_ld = {
        "@context": "https://schema.org", "@type": "Article",
        "@id": "https://astraiva.app/guides/how-often-to-water-houseplants.html#article",
        "headline": "How often should you water houseplants?",
        "description": desc,
        "datePublished": "2026-12-30", "dateModified": "2026-12-30", "inLanguage": "en",
        "author": {"@id": "https://astraiva.app/#founder"}, "publisher": {"@id": "https://astraiva.app/#organization"},
        "mainEntityOfPage": "https://astraiva.app/guides/how-often-to-water-houseplants.html",
    }
    crumb_ld = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Astraiva", "item": "https://astraiva.app/"},
            {"@type": "ListItem", "position": 2, "name": "Guides", "item": "https://astraiva.app/guides/heic-to-jpg.html"},
            {"@type": "ListItem", "position": 3, "name": "How often to water houseplants"},
        ],
    }

    html = f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">

  <title>{title} | Silvae</title>
  <meta name="description" content="{desc}">
  <meta name="author" content="Tushant Sharma">
  <meta name="robots" content="index, follow">
  <meta name="theme-color" content="#0c0c11">
  <link rel="canonical" href="https://astraiva.app/guides/how-often-to-water-houseplants.html">
{FONT_PRELOAD}

  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Astraiva">
  <meta property="og:locale" content="en_US">
  <meta property="og:url" content="https://astraiva.app/guides/how-often-to-water-houseplants.html">
  <meta property="og:title" content="{title} | Silvae">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="https://astraiva.app/assets/img/silvae-garden-2026.jpg">
  <meta property="og:image:width" content="1280">
  <meta property="og:image:height" content="720">
  <meta property="og:image:type" content="image/jpeg">
  <meta property="og:image:alt" content="Silvae plant care app showing a watering schedule">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title} | Silvae">
  <meta name="twitter:description" content="{desc}">
  <meta name="twitter:image" content="https://astraiva.app/assets/img/silvae-garden-2026.jpg">
  <meta name="twitter:image:alt" content="Silvae plant care app showing a watering schedule">

  <link rel="icon" type="image/x-icon" href="../favicon.ico">
  <link rel="icon" type="image/png" sizes="32x32" href="../favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="16x16" href="../favicon-16x16.png">
  <link rel="apple-touch-icon" sizes="180x180" href="../apple-touch-icon.png">
  <link rel="icon" type="image/svg+xml" href="../favicon.svg">
  <link rel="stylesheet" href="../css/fonts.css">
  <link rel="stylesheet" href="../css/style.css">
  <script>
    try {{
      var t = localStorage.getItem("astraiva-theme");
      if (!t) t = window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", t);
    }} catch (e) {{}}
  </script>
  <script src="../js/consent.js" defer></script>
  <script type="application/ld+json">{json.dumps(article_ld)}</script>
  <script type="application/ld+json">{json.dumps(crumb_ld)}</script>
  <script type="application/ld+json">{json.dumps(faq_ld)}</script>
</head>
<body>

{HEADER}

  <main id="content">

    <section class="legal-hero">
      <div class="container">
        <div class="legal-hero-inner">
          <p class="section-label">Plant care guide</p>
          <h1>How often should you water houseplants?</h1>
          <p>There is no single answer that works for every plant. Species, pot, soil, light, season and weather all change how fast the soil dries. Here is how to read it properly.</p>
          <div class="legal-meta">
            <span>Updated 30 December 2026</span>
            <span>By Tushant Sharma</span>
          </div>
        </div>
      </div>
    </section>

    <section class="legal-body">
      <div class="container">

        <figure class="qm-shot">
          <img src="../assets/img/silvae-garden-2026.jpg" alt="Silvae app showing four plants with watering reminders" width="1280" height="720" loading="eager">
        </figure>

        <div class="legal-prose">

          <div class="legal-callout">
            <p><strong>Skip the guesswork.</strong> Silvae builds a care plan for each plant from its pot size and type, soil, season and the weather at your location, then tells you the next date and amount.</p>
            <p style="margin-top: 14px;">
              <a class="btn btn-primary" href="https://play.google.com/store/apps/details?id=org.silvae" target="_blank" rel="noopener">Get Silvae free on Google Play</a>
              <a class="btn btn-ghost" href="https://silvae.vercel.app/" target="_blank" rel="noopener">Open the web app</a>
              <a class="btn btn-ghost" href="../tools/pet-safe-plants.html">Check pet safety</a>
            </p>
          </div>

          <h2>The short answer</h2>
          <p>Water when the top 2 to 3 cm of soil feels dry, and water thoroughly until a little drains out of the bottom. For most common houseplants that works out to once every 7 to 14 days, more often in spring and summer and less in winter. Succulents and snake plants can go 2 to 3 weeks between waterings. Calatheas, peace lilies and ferns like soil that is lightly moist and may want water every 3 to 5 days in the growing season.</p>

          <h2>Why "water weekly" fails</h2>
          <p>A reminder that fires every Sunday ignores the things that actually change how fast a pot dries:</p>
          <ul>
            <li><strong>Species.</strong> A snake plant is built for drought. A peace lily is not.</li>
            <li><strong>Pot size.</strong> Small pots dry quickly; large pots hold a lot of water. An 8 cm pot can dry in 2 days where a 30 cm pot stays damp for a week.</li>
            <li><strong>Pot material.</strong> Terracotta is porous and wicks moisture out of the soil. Glazed ceramic and plastic keep it in. Self-watering pots hold a reserve.</li>
            <li><strong>Soil.</strong> Cactus and orchid mixes drain fast. Peaty or coir-based mixes hold water much longer.</li>
            <li><strong>Light.</strong> Bright light means faster growth and faster drying. A dark corner slows both.</li>
            <li><strong>Season.</strong> Most plants grow fast in spring and slow down in autumn and winter. And seasons are flipped in the southern hemisphere: December in South Africa is summer.</li>
            <li><strong>Weather.</strong> A hot, dry, windy week dries soil much faster than a cool, humid one. Outdoor plants are at the mercy of sun and rain.</li>
          </ul>

          <h2>Typical watering intervals for 14 common houseplants</h2>
          <p>These are starting points for a typical indoor spot in the growing season, not fixed rules. The amount is the species' usual watering for a medium pot; a smaller or larger pot needs less or more. Tap a plant to open its full care guide.</p>
          <div class="legal-table-wrap">
            <table class="legal-table">
              <thead><tr><th scope="col">Plant</th><th scope="col">Typical interval</th><th scope="col">Typical amount</th><th scope="col">Pets</th></tr></thead>
              <tbody>
{table_rows}
              </tbody>
            </table>
          </div>
          <p class="legal-note">Each species page on the Silvae web app shows the full care guide: light, temperature, humidity, feeding, repotting and pet toxicity.</p>

          <h2>How to check if a plant needs water</h2>
          <ol>
            <li><strong>Use a finger.</strong> Push a finger into the soil up to the second knuckle. If it is dry, water. If it is still damp and cool, wait a day or two.</li>
            <li><strong>Feel the pot weight.</strong> A dry pot is noticeably light. Lift it before and after watering a couple of times to learn the difference.</li>
            <li><strong>Look at the leaves.</strong> Drooping leaves usually mean the soil is dry (unless the plant is overwatered and the roots are rotting). Yellowing lower leaves and soil that never dries point to too much water.</li>
            <li><strong>Water thoroughly.</strong> Pour until water runs out of the drainage holes, then empty the saucer. Little sips leave dry pockets and encourage shallow roots.</li>
          </ol>

          <h2>Signs you are overwatering</h2>
          <ul>
            <li>Yellow or brown mushy leaves, starting from the bottom or the base.</li>
            <li>Soil that stays wet for more than a week.</li>
            <li>Fungus gnats around the pot.</li>
            <li>A sour smell from the soil and roots that are brown or soft.</li>
            <li>Leaves wilting even though the soil is wet (a classic sign of root rot).</li>
          </ul>

          <h2>Signs you are underwatering</h2>
          <ul>
            <li>Leaves that droop or curl inward and feel dry.</li>
            <li>Crispy brown leaf edges and tips.</li>
            <li>Soil that has pulled away from the sides of the pot.</li>
            <li>Older leaves dropping while new growth is still healthy.</li>
          </ul>

          <h2>How Silvae turns this into a date</h2>
          <p>Silvae starts with the species' typical interval, then adjusts it for the things above: pot size and type, soil, season, indoor or outdoor placement and the real weather at your location. It also checks the light level and whether a plant is in water (glass pots get a weekly water refresh instead of a watering schedule). When you tell it "watered" or "still moist", it recalculates from the actual date and your feedback.</p>

          <h2>Questions</h2>
          {"".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faqs)}

          <div class="legal-callout">
            <p><strong>Keep every plant on track.</strong> Silvae is free plant care for Android and web. Every plant gets a watering and feeding plan, a plant doctor, a 400-species library and a growth journal. Core care is free; no ads and no data selling.</p>
            <p style="margin-top: 14px;">
              <a class="btn btn-primary" href="https://play.google.com/store/apps/details?id=org.silvae" target="_blank" rel="noopener">Get Silvae on Google Play</a>
              <a class="btn btn-ghost" href="https://silvae.vercel.app/" target="_blank" rel="noopener">Open the web app</a>
              <a class="btn btn-ghost" href="../apps/silvae.html">About Silvae</a>
            </p>
          </div>

          <p class="form-note">Disclosure: Silvae is made by Astraiva, the studio behind this guide. This is general care information, not advice from a professional horticulturist.</p>

        </div>
      </div>
    </section>

  </main>

{FOOTER}

  <script src="../js/main.js"></script>
</body>
</html>
"""
    OUT.write_text(html, encoding="utf-8")
    print("wrote", OUT, len(html), "bytes")


if __name__ == "__main__":
    main()
