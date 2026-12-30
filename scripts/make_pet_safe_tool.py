"""Generate the free Pet-Safe Plant Checker tool on the Astraiva website.

Reads the 400-species catalog from data/species/*.json and writes
D:/Dev/Astraiva Website/tools/pet-safe-plants.html (or ../Astraiva Website).

Run: python scripts/make_pet_safe_tool.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "species"
SITE = Path(r"D:\Dev\Astraiva Website")
if not SITE.exists():
    SITE = ROOT.parent / "Astraiva Website"
OUT = SITE / "tools" / "pet-safe-plants.html"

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


def load_plants():
    rows = []
    for p in sorted(DATA.glob("*.json")):
        s = json.loads(p.read_text(encoding="utf-8"))
        rows.append({
            "name": (s.get("commonNames") or [s["scientificName"]])[0],
            "sci": s["scientificName"],
            "slug": s["slug"],
            "toxic": bool(s["toxicity"].get("pets")),
            "note": s["toxicity"].get("note") or "",
        })
    rows.sort(key=lambda r: r["name"].lower())
    return rows


def main():
    plants = load_plants()
    data_js = json.dumps([[r["name"], r["sci"], r["slug"], r["note"], 1 if r["toxic"] else 0] for r in plants], ensure_ascii=False, separators=(",", ":"))
    toxic_count = sum(1 for r in plants if r["toxic"])
    safe_count = len(plants) - toxic_count

    title = "Pet-Safe Plant Checker: 400 houseplants and cats or dogs | Free"
    desc = (f"Search {len(plants)} houseplants to see if they are toxic to cats or dogs. "
            f"{safe_count} are pet-safe and {toxic_count} are toxic. Free, no upload, no account.")
    faq = [
        ("Is this pet-safe plant checker free?", "Yes. It is free, needs no sign-up and works in your browser."),
        ("Is the list complete?",
         "It covers the 400 species in the Silvae library. Many common houseplants are included. If a plant is not listed, check the ASPCA toxic plants list or ask your vet before bringing it home."),
    ]
    faq = [
        ("Is this pet-safe plant checker free?", "Yes. It is free, needs no sign-up and works in your browser."),
        ("How accurate is the data?",
         "The list is a starting point based on toxicity notes in the Silvae plant library. Sensitivity varies by animal and by how much was eaten. If a pet has eaten a plant and looks unwell, call your vet or a poison helpline right away."),
        ("What should I do if my pet ate a toxic plant?",
         "Remove the pet from the plant, rinse its mouth if safe, and call your vet. Tell them the plant name and how much was eaten. Do not wait for symptoms."),
        ("Is the list complete?",
         "It covers the 400 species in the Silvae library. Many common houseplants are included. If a plant is not listed, check the ASPCA toxic plants list or ask your vet before bringing it home."),
    ]
    faq_ld = {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq],
    }
    app_ld = {
        "@context": "https://schema.org", "@type": "WebApplication",
        "name": "Pet-Safe Plant Checker",
        "url": "https://astraiva.app/tools/pet-safe-plants.html",
        "description": desc,
        "applicationCategory": "LifestyleApplication",
        "operatingSystem": "Any",
        "browserRequirements": "Requires JavaScript",
        "isAccessibleForFree": True,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "publisher": {"@id": "https://astraiva.app/#organization"},
    }
    crumb_ld = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Astraiva", "item": "https://astraiva.app/"},
            {"@type": "ListItem", "position": 2, "name": "Pet-Safe Plant Checker"},
        ],
    }

    html = f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">

  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="author" content="Astraiva, Tushant Sharma">
  <meta name="robots" content="index, follow">
  <meta name="theme-color" content="#0c0c11">
  <link rel="canonical" href="https://astraiva.app/tools/pet-safe-plants.html">
{FONT_PRELOAD}

  <!-- Open Graph -->
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Astraiva">
  <meta property="og:locale" content="en_US">
  <meta property="og:url" content="https://astraiva.app/tools/pet-safe-plants.html">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="https://astraiva.app/assets/img/silvae-discover-2026.jpg">
  <meta property="og:image:width" content="1280">
  <meta property="og:image:height" content="720">
  <meta property="og:image:type" content="image/jpeg">
  <meta property="og:image:alt" content="Pet-safe plant checker by Astraiva">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{desc}">
  <meta name="twitter:image" content="https://astraiva.app/assets/img/silvae-discover-2026.jpg">
  <meta name="twitter:image:alt" content="Pet-safe plant checker by Astraiva">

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
  <script type="application/ld+json">{json.dumps(app_ld)}</script>
  <script type="application/ld+json">{json.dumps(crumb_ld)}</script>
  <script type="application/ld+json">{json.dumps(faq_ld)}</script>
</head>
<body>

{HEADER}

  <main id="content">

    <section class="legal-hero">
      <div class="container">
        <div class="legal-hero-inner">
          <p class="section-label">Free tool &middot; No upload &middot; No account</p>
          <h1>Is this plant safe for cats and dogs?</h1>
          <p>Search {len(plants)} houseplants to see if they are toxic to pets, and what to watch for. {safe_count} are pet-safe, {toxic_count} are toxic.</p>
        </div>
      </div>
    </section>

    <section class="legal-body">
      <div class="container">
        <div class="legal-prose" style="max-width: 880px;">

          <div class="plant-tool">
            <label class="plant-search-label" for="plantSearch">Search a plant name</label>
            <input id="plantSearch" class="plant-search" type="search" placeholder="Monstera, pothos, snake plant, lily..." autocomplete="off">
            <div class="plant-filters" role="group" aria-label="Filter by pet safety">
              <button type="button" class="plant-filter is-active" data-filter="all">All ({len(plants)})</button>
              <button type="button" class="plant-filter" data-filter="safe">Pet-safe ({safe_count})</button>
              <button type="button" class="plant-filter" data-filter="toxic">Toxic ({toxic_count})</button>
            </div>
            <p id="plantCount" class="plant-count" role="status" aria-live="polite"></p>
            <ul id="plantResults" class="plant-results" aria-label="Plant results"></ul>
            <p id="plantEmpty" class="plant-empty" hidden>No plant in the 400-species library matches that name. Try a common name like "pothos" or a Latin name like "Ficus".</p>
          </div>

          <h2>How to use it</h2>
          <ol>
            <li><strong>Type the plant's common or Latin name.</strong> Results filter as you type.</li>
            <li><strong>Read the badge.</strong> "Safe" means the species is generally considered non-toxic to cats and dogs. "Toxic" means it can cause illness if eaten.</li>
            <li><strong>Open the care guide</strong> for watering, light and feeding details on the Silvae web app.</li>
          </ol>

          <h2>If your pet has eaten a plant</h2>
          <div class="legal-callout">
            <p><strong>Call your vet right away.</strong> Move your pet away from the plant, rinse its mouth gently with water if it is safe to do so, and tell the vet the plant name and how much was eaten. Do not wait for symptoms to appear. Signs of poisoning can include vomiting, drooling, mouth irritation, trouble swallowing, lethargy or tremors.</p>
          </div>

          <h2>What safe and toxic mean here</h2>
          <p>The list is based on toxicity notes in the Silvae plant library. "Toxic" means the plant is known to be harmful to cats or dogs if chewed or eaten, usually because of insoluble calcium oxalates, saponins or other compounds. "Safe" means it is generally considered non-toxic, but any plant can cause a mild stomach upset if an animal eats a lot of it. Sensitivity varies by animal. If in doubt, keep the plant out of reach and ask your vet.</p>

          <h2>Questions</h2>
          {"".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faq)}

          <div class="legal-callout">
            <p><strong>Track your plants and keep them healthy.</strong> Silvae is a free plant care app for Android and web. Every plant gets a care plan, a growth journal and a Plant Doctor for when leaves look wrong. Core care is free; no ads and no data selling.</p>
            <p style="margin-top: 14px;">
              <a class="btn btn-primary" href="https://play.google.com/store/apps/details?id=org.silvae" target="_blank" rel="noopener">Get Silvae on Google Play</a>
              <a class="btn btn-ghost" href="https://silvae.vercel.app/" target="_blank" rel="noopener">Open the web app</a>
              <a class="btn btn-ghost" href="../apps/silvae.html">About Silvae</a>
            </p>
          </div>

          <p class="form-note">Disclosure: Silvae is made by Astraiva, the studio behind this free tool. The tool works without the app. This is general information, not veterinary advice.</p>

        </div>
      </div>
    </section>

  </main>

{FOOTER}

  <script src="../js/main.js"></script>
  <script>
  (function() {{
    var PLANTS = {data_js};
    var list = document.getElementById("plantResults");
    var search = document.getElementById("plantSearch");
    var count = document.getElementById("plantCount");
    var empty = document.getElementById("plantEmpty");
    var filters = document.querySelectorAll(".plant-filter");
    var activeFilter = "all";
    var MAX = 60;

    function esc(s) {{
      return String(s).replace(/[&<>"]/g, function(c) {{ return {{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}}[c]; }});
    }}

    function render() {{
      var q = search.value.trim().toLowerCase();
      var out = [];
      for (var i = 0; i < PLANTS.length; i++) {{
        var p = PLANTS[i];
        var toxic = p[4] === 1;
        if (activeFilter === "safe" && toxic) continue;
        if (activeFilter === "toxic" && !toxic) continue;
        if (q && (p[0] + " " + p[1]).toLowerCase().indexOf(q) === -1) continue;
        out.push(p);
      }}
      count.textContent = "Showing " + Math.min(out.length, MAX) + " of " + out.length + " plants";
      empty.hidden = out.length !== 0;
      var html = "";
      for (var j = 0; j < out.length && j < MAX; j++) {{
        var row = out[j];
        var tox = row[4] === 1;
        html += '<li class="plant-row">' +
          '<div class="plant-main"><strong>' + esc(row[0]) + '</strong><em>' + esc(row[1]) + '</em>' +
          (row[3] ? '<span class="plant-note">' + esc(row[3]) + '</span>' : '') +
          '</div>' +
          '<div class="plant-side"><span class="plant-badge ' + (tox ? 'is-toxic' : 'is-safe') + '">' + (tox ? 'Toxic to pets' : 'Pet-safe') + '</span>' +
          '<a class="plant-guide" href="https://silvae.vercel.app/species/' + encodeURIComponent(row[2]) + '" target="_blank" rel="noopener">Care guide</a></div>' +
          '</li>';
      }}
      list.innerHTML = html;
    }}

    filters.forEach(function(btn) {{
      btn.addEventListener("click", function() {{
        filters.forEach(function(b) {{ b.classList.remove("is-active"); }});
        btn.classList.add("is-active");
        activeFilter = btn.getAttribute("data-filter");
        render();
      }});
    }});
    search.addEventListener("input", render);
    render();
  }})();
  </script>

  <style>
    .plant-tool {{ margin: 8px 0 34px; }}
    .plant-search-label {{ display: block; font-weight: 700; margin-bottom: 8px; }}
    .plant-search {{ width: 100%; font-size: 18px; padding: 14px 16px; border-radius: 14px; border: 1px solid var(--border, #263646); background: var(--surface, #14141b); color: var(--text, #f4f7fa); }}
    .plant-search:focus {{ outline: 2px solid var(--accent, #7adcce); outline-offset: 2px; }}
    .plant-filters {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 14px 0 10px; }}
    .plant-filter {{ cursor: pointer; border: 1px solid var(--border, #263646); background: transparent; color: var(--text-2, #b0bcc7); border-radius: 999px; padding: 8px 14px; font-size: 14px; }}
    .plant-filter.is-active {{ background: var(--accent, #7adcce); color: #071410; border-color: transparent; font-weight: 700; }}
    .plant-count {{ color: var(--text-3, #92929c); font-size: 13px; margin: 0 0 8px; }}
    .plant-results {{ list-style: none; margin: 0; padding: 0; display: grid; gap: 8px; }}
    .plant-row {{ display: flex; justify-content: space-between; gap: 12px; align-items: center; padding: 12px 14px; border: 1px solid var(--border, #263646); border-radius: 14px; background: var(--surface, #14141b); }}
    .plant-main {{ display: flex; flex-direction: column; gap: 2px; min-width: 0; }}
    .plant-main strong {{ font-size: 16px; }}
    .plant-main em {{ font-style: italic; color: var(--text-2, #b0bcc7); font-size: 13px; }}
    .plant-note {{ color: var(--text-3, #92929c); font-size: 12px; line-height: 1.35; }}
    .plant-side {{ display: flex; flex-direction: column; align-items: flex-end; gap: 6px; flex-shrink: 0; }}
    .plant-badge {{ font-size: 12px; font-weight: 700; padding: 5px 10px; border-radius: 999px; white-space: nowrap; }}
    .plant-badge.is-safe {{ background: rgba(70, 190, 130, .16); color: #5fe0a2; }}
    .plant-badge.is-toxic {{ background: rgba(240, 90, 80, .16); color: #ff8a7d; }}
    [data-theme="light"] .plant-badge.is-safe {{ color: #157347; }}
    [data-theme="light"] .plant-badge.is-toxic {{ color: #b42318; }}
    .plant-guide {{ font-size: 12px; color: var(--accent, #7adcce); text-decoration: underline; }}
    .plant-empty {{ margin-top: 12px; color: var(--text-2, #b0bcc7); }}
    @media (max-width: 520px) {{
      .plant-row {{ flex-direction: column; align-items: flex-start; }}
      .plant-side {{ flex-direction: row; align-items: center; }}
    }}
  </style>
</body>
</html>
"""
    OUT.write_text(html, encoding="utf-8")
    print("wrote", OUT, len(html), "bytes")


if __name__ == "__main__":
    main()
