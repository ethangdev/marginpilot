#!/usr/bin/env python3
"""
MarginPilot Zero-Dependency Static Site Generator.
Builds dist/ with homepage, 25+ programmatic SEO calculator pages, auto-published guides,
JSON-LD FAQ structured data, sitemap.xml, robots.txt, and rss.xml.
"""
import html
import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SRC_DIR = ROOT / "src"
DIST_DIR = ROOT / "dist"


def load_json(path: Path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def esc(text: str) -> str:
    return html.escape(str(text or ""), quote=True)


def render_header(config: dict, root_rel: str, active_nav: str = "home") -> str:
    brand = config["brand"]["name"]
    pro_price = config["monetization"]["pro_price_display"]
    return f"""
<header class="site-header">
  <div class="container header-inner">
    <a class="brand" href="{root_rel}index.html">
      <span class="brand-mark">M</span>
      <span>{esc(brand)}</span>
    </a>
    <nav class="nav-links" aria-label="Main navigation">
      <a href="{root_rel}calculators/shopify-profit-calculator/index.html" class="{'active' if active_nav=='shopify' else ''}">Shopify</a>
      <a href="{root_rel}calculators/etsy-fee-calculator/index.html" class="{'active' if active_nav=='etsy' else ''}">Etsy</a>
      <a href="{root_rel}calculators/amazon-fba-profit-calculator/index.html" class="{'active' if active_nav=='amazon_fba' else ''}">Amazon FBA</a>
      <a href="{root_rel}calculators/tiktok-shop-profit-calculator/index.html" class="{'active' if active_nav=='tiktok_shop' else ''}">TikTok Shop</a>
      <a href="{root_rel}calculators/print-on-demand-margin-calculator/index.html" class="{'active' if active_nav=='pod' else ''}">POD</a>
      <a href="{root_rel}index.html#directory">All Tools</a>
    </nav>
    <div class="header-actions">
      <button id="themeToggle" class="btn btn-ghost" type="button">Light Mode</button>
      <button id="headerProBadge" class="pro-badge" type="button" data-open-pro>GET PRO ({esc(pro_price)})</button>
    </div>
  </div>
</header>
"""


def render_pro_modal(config: dict) -> str:
    m = config["monetization"]
    return f"""
<div id="proModal" class="modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="proModalTitle">
  <div class="modal-card">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
      <span class="pro-badge">MARGINPILOT PRO</span>
      <button id="closeProModal" class="btn btn-ghost btn-sm" type="button">Close</button>
    </div>
    <h2 id="proModalTitle" style="margin:0 0 8px;font-size:1.3rem;">{esc(m['pro_product_name'])}</h2>
    <p style="margin:0 0 14px;color:var(--text-muted);font-size:0.92rem;">
      Unlock unlimited Bulk CSV SKU auditing, downloadable CSV margin audits, plus the 4-tab 2026 Master Excel/Google Sheets Profit Workbook &amp; Scaling Playbook.
    </p>
    <ul style="margin:0 0 16px;padding-left:18px;font-size:0.9rem;color:var(--text-soft);">
      <li>Unlimited Bulk SKU Profitability Auditor &amp; CSV Export</li>
      <li>4-Tab Master Excel &amp; Google Sheets Workbook (Live Formulas)</li>
      <li>2026 E-Commerce Margin &amp; Break-Even ROAS Scaling Playbook</li>
      <li>{esc(m['pro_billing_note'])}</li>
    </ul>
    <a class="btn btn-primary" style="width:100%;margin-bottom:14px;" href="{esc(m['checkout_url'])}" target="_blank" rel="noopener noreferrer">
      Get Instant Access — {esc(m['pro_price_display'])} &rarr;
    </a>
    <div class="divider"></div>
    <label for="licenseKeyInput" style="display:block;font-size:0.82rem;font-weight:600;margin-bottom:6px;">
      Already purchased? Enter your license key (or try <code>{esc(m['demo_license_key'])}</code>):
    </label>
    <div style="display:flex;gap:8px;">
      <input id="licenseKeyInput" type="text" placeholder="XXXX-XXXX-XXXX-XXXX" />
      <button id="activateLicenseBtn" class="btn" type="button">Activate</button>
    </div>
    <p id="licenseStatus" class="small-note" style="margin:8px 0 0;"></p>
  </div>
</div>
"""


def render_calculator_section(config: dict, platforms: dict) -> str:
    tabs_html = "\n".join(
        f'<button type="button" class="platform-tab" data-platform="{esc(pid)}">{esc(p["name"])}</button>'
        for pid, p in platforms.items()
    )
    pro_price = config["monetization"]["pro_price_display"]
    nl_action = config["monetization"].get("newsletter_action_url", "")
    form_attrs = f'action="{esc(nl_action)}" method="POST"' if nl_action else ""

    return f"""
<div class="platform-tabs" role="tablist" aria-label="Select e-commerce platform">
  {tabs_html}
</div>

<section class="calc-grid" aria-label="Profit calculator">
  <div class="card">
    <h2 class="card-title">
      <span>1. Unit Economics &amp; Fee Inputs</span>
      <span class="small-note">Live calculation</span>
    </h2>
    <div class="form-grid">
      <div class="form-group full">
        <label for="presetSelect">Platform Fee Tier <span class="hint">2026 rates</span></label>
        <select id="presetSelect"></select>
      </div>
      <div class="form-group">
        <label for="salePrice">Sale Price ($)</label>
        <input id="salePrice" type="number" step="0.01" min="0" />
      </div>
      <div class="form-group">
        <label for="shippingCharged">Shipping Charged ($)</label>
        <input id="shippingCharged" type="number" step="0.01" min="0" />
      </div>
      <div class="form-group">
        <label for="cogs">Product COGS ($)</label>
        <input id="cogs" type="number" step="0.01" min="0" />
      </div>
      <div class="form-group">
        <label for="shippingCost">Your Shipping Cost ($)</label>
        <input id="shippingCost" type="number" step="0.01" min="0" />
      </div>
      <div class="form-group">
        <label for="adCpa">Ad Spend / CPA ($)</label>
        <input id="adCpa" type="number" step="0.01" min="0" />
      </div>
      <div class="form-group">
        <label for="fulfillmentFee">FBA / 3PL Pick Fee ($)</label>
        <input id="fulfillmentFee" type="number" step="0.01" min="0" />
      </div>
      <div class="form-group">
        <label for="returnRatePct">Return Allowance (%)</label>
        <input id="returnRatePct" type="number" step="0.5" min="0" max="50" />
      </div>
      <div class="form-group">
        <label for="dailyUnits">Projected Orders / Day</label>
        <input id="dailyUnits" type="number" step="1" min="1" />
      </div>
    </div>

    <div class="divider"></div>
    <p style="margin:0 0 6px;font-size:0.82rem;font-weight:700;color:var(--text-soft);">2026 Fee Rules Applied</p>
    <ul id="platformFeeNotes" style="margin:0;padding-left:18px;font-size:0.82rem;color:var(--text-muted);"></ul>
  </div>

  <div class="card">
    <h2 class="card-title">
      <span>2. Live Profit &amp; Break-Even Dashboard</span>
      <span class="small-note">USD per order</span>
    </h2>

    <div class="kpi-grid">
      <div id="kpiNetProfitBox" class="kpi-box highlight-pos">
        <div class="kpi-label">Net Profit / Order</div>
        <div id="kpiNetProfit" class="kpi-value pos">$0.00</div>
        <div id="kpiDaily" class="kpi-sub">$0.00/day net</div>
      </div>
      <div class="kpi-box">
        <div class="kpi-label">Net Margin</div>
        <div id="kpiMargin" class="kpi-value">0.0%</div>
        <div class="kpi-sub">ROI: <span id="kpiRoi">0%</span></div>
      </div>
      <div class="kpi-box">
        <div class="kpi-label">Break-Even ROAS</div>
        <div id="kpiRoas" class="kpi-value">0.00x</div>
        <div id="kpiMaxCpa" class="kpi-sub">Max CPA: $0.00</div>
      </div>
      <div class="kpi-box">
        <div class="kpi-label">Monthly Net Profit</div>
        <div id="kpiMonthly" class="kpi-value pos">$0.00</div>
        <div class="kpi-sub">After plan fee</div>
      </div>
      <div class="kpi-box">
        <div class="kpi-label">Platform Fees</div>
        <div id="kpiFees" class="kpi-value">$0.00</div>
        <div id="kpiFeePct" class="kpi-sub">0% of order</div>
      </div>
      <div class="kpi-box">
        <div class="kpi-label">Upgrade Toolkit</div>
        <div style="margin-top:6px;">
          <button class="btn btn-primary btn-sm" style="width:100%;" type="button" data-open-pro>Pro Excel Kit ({esc(pro_price)})</button>
        </div>
        <div class="kpi-sub">Bulk CSV + 4-tab sheet</div>
      </div>
    </div>

    <div class="stacked-bar" aria-label="Order revenue breakdown">
      <div id="barCogs" class="bar-seg seg-cogs" title="COGS"></div>
      <div id="barShip" class="bar-seg seg-ship" title="Shipping & Fulfillment"></div>
      <div id="barFees" class="bar-seg seg-fees" title="Platform Fees & Returns"></div>
      <div id="barAds" class="bar-seg seg-ads" title="Ad Spend"></div>
      <div id="barProfit" class="bar-seg seg-profit" title="Net Profit"></div>
      <div id="barLoss" class="bar-seg seg-loss" title="Net Loss"></div>
    </div>
    <div class="legend">
      <span class="legend-item"><i class="dot" style="background:#3b82f6"></i>COGS</span>
      <span class="legend-item"><i class="dot" style="background:#8b5cf6"></i>Shipping/FBA</span>
      <span class="legend-item"><i class="dot" style="background:#f59e0b"></i>Fees &amp; Returns</span>
      <span class="legend-item"><i class="dot" style="background:#ec4899"></i>Ads</span>
      <span class="legend-item"><i class="dot" style="background:#10b981"></i>Net Profit</span>
    </div>

    <table class="breakdown-table">
      <tbody id="breakdownBody"></tbody>
    </table>

    <div class="goal-box">
      <div class="goal-header">
        <strong>Daily Profit Goal Solver</strong>
        <label class="goal-input-inline">
          Target $/day:
          <input id="dailyProfitGoal" type="number" step="10" min="10" value="100" />
        </label>
      </div>
      <div class="goal-metrics">
        <div><span>Orders Needed</span><strong id="goalUnits">—</strong></div>
        <div><span>Daily Revenue</span><strong id="goalRevenue">—</strong></div>
        <div><span>Daily Ad Budget</span><strong id="goalAdBudget">—</strong></div>
      </div>
    </div>
  </div>
</section>

<section class="section card">
  <div class="section-head">
    <div>
      <h2>Cross-Channel Profit Comparison</h2>
      <p>Same product economics tested simultaneously across Shopify, Etsy, Amazon FBA, eBay, TikTok Shop, and POD.</p>
    </div>
  </div>
  <div class="table-wrap">
    <table class="data-table">
      <thead>
        <tr>
          <th>Channel</th>
          <th>Platform Fees</th>
          <th>Break-Even ROAS</th>
          <th>Net Profit / Order</th>
          <th>Net Margin</th>
          <th>Est. Monthly Profit</th>
        </tr>
      </thead>
      <tbody id="compareBody"></tbody>
    </table>
  </div>
</section>

<section class="section pro-grid">
  <div class="card">
    <div class="section-head" style="margin-bottom:10px;">
      <div>
        <h2>Bulk CSV SKU Profitability Auditor <span class="pro-badge">PRO</span></h2>
        <p>Audit an entire catalog in seconds. Flag money-losing SKUs before scaling ads.</p>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <label class="btn btn-sm" for="csvFileInput">Upload CSV</label>
        <input id="csvFileInput" type="file" accept=".csv" style="display:none;" />
        <button id="exportCsvBtn" class="btn btn-primary btn-sm" type="button">Export Audit CSV</button>
      </div>
    </div>

    <div id="proLockBanner" class="pro-lock-banner">
      <div>
        <strong>Previewing 3 of 6 sample SKUs.</strong>
        <div class="small-note">Unlock Pro ({esc(pro_price)} once) for unlimited CSV upload, CSV export, and the 4-tab Master Excel Workbook.</div>
      </div>
      <button class="btn btn-primary btn-sm" type="button" data-open-pro>Unlock Pro &rarr;</button>
    </div>

    <p id="bulkSummary" class="small-note" style="margin:0 0 10px;"></p>
    <div class="table-wrap">
      <table class="data-table">
        <thead>
          <tr>
            <th>SKU</th>
            <th>Channel</th>
            <th>Price</th>
            <th>Fees</th>
            <th>Net Profit</th>
            <th>Margin</th>
            <th>BE ROAS</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody id="bulkAuditBody"></tbody>
      </table>
    </div>
  </div>

  <div class="card">
    <div class="section-head" style="margin-bottom:10px;">
      <div>
        <h2>Price vs. Ad CPA Sensitivity Heatmap</h2>
        <p>Instant stress-test of your unit profit across pricing shifts and rising ad costs.</p>
      </div>
    </div>
    <div class="table-wrap">
      <table id="sensitivityTable" class="heatmap-table"></table>
    </div>
  </div>
</section>

<section class="section growth-grid">
  <div id="affiliateCard" class="card affiliate-card"></div>
  <div class="card">
    <span class="aff-badge" style="background:rgba(59,130,246,0.16);color:#60a5fa;">Free Weekly Brief</span>
    <h3 style="margin:0 0 6px;font-size:1.08rem;">2026 Fee Change Alerts &amp; Margin Playbooks</h3>
    <p style="margin:0;color:var(--text-muted);font-size:0.9rem;">
      Get notified the moment Amazon, Etsy, Shopify, or TikTok Shop updates seller fees—plus one actionable margin teardown every week.
    </p>
    <form id="newsletterForm" class="newsletter-form" {form_attrs}>
      <input type="email" name="email" required placeholder="you@yourstore.com" aria-label="Email address" />
      <button class="btn btn-primary" type="submit">Join Free</button>
    </form>
    <p id="newsletterMsg" class="small-note" style="margin:8px 0 0;"></p>
  </div>
</section>
"""


def render_footer(config: dict, root_rel: str) -> str:
    brand = config["brand"]["name"]
    year = config["brand"]["year"]
    return f"""
<footer class="site-footer">
  <div class="container footer-grid">
    <div>
      <strong>{esc(brand)}</strong> &copy; {year} — Free 2026 E-Commerce Unit Economics Suite.<br/>
      <span class="small-note">Estimates use published 2026 US seller fee schedules. Always verify category-specific overrides in your seller portal.</span>
    </div>
    <div style="display:flex;gap:14px;flex-wrap:wrap;">
      <a href="{root_rel}index.html">Home</a>
      <a href="{root_rel}calculators/shopify-profit-calculator/index.html">Shopify</a>
      <a href="{root_rel}calculators/etsy-fee-calculator/index.html">Etsy</a>
      <a href="{root_rel}calculators/amazon-fba-profit-calculator/index.html">Amazon FBA</a>
      <a href="{root_rel}sitemap.xml">Sitemap</a>
      <a href="{root_rel}rss.xml">RSS</a>
    </div>
  </div>
</footer>
"""


def build_faq_schema(faqs: list) -> str:
    if not faqs:
        return ""
    schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": item["q"],
                "acceptedAnswer": {"@type": "Answer", "text": item["a"]},
            }
            for item in faqs
        ],
    }
    return f'<script type="application/ld+json">{json.dumps(schema)}</script>'


def render_page_shell(
    config: dict,
    platforms: dict,
    *,
    title: str,
    meta_desc: str,
    canonical_path: str,
    root_rel: str,
    active_nav: str,
    body_html: str,
    page_ctx: dict,
    extra_schema: str = "",
) -> str:
    site_url = config["brand"]["site_url"].rstrip("/")
    canonical_url = f"{site_url}/{canonical_path.lstrip('/')}" if canonical_path else f"{site_url}/"
    embedded_data = json.dumps({"config": config, "platforms": platforms})
    embedded_ctx = json.dumps(page_ctx)

    webapp_schema = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "WebApplication",
            "name": config["brand"]["name"],
            "url": canonical_url,
            "applicationCategory": "BusinessApplication",
            "operatingSystem": "All",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        }
    )

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(meta_desc)}" />
  <link rel="canonical" href="{esc(canonical_url)}" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(meta_desc)}" />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="{esc(canonical_url)}" />
  <meta name="twitter:card" content="summary_large_image" />
  <link rel="alternate" type="application/rss+xml" title="{esc(config['brand']['name'])} Guides" href="{root_rel}rss.xml" />
  <link rel="stylesheet" href="{root_rel}assets/styles.css" />
  <script type="application/ld+json">{webapp_schema}</script>
  {extra_schema}
</head>
<body>
  {render_header(config, root_rel, active_nav)}
  <main class="container">
    {body_html}
  </main>
  {render_footer(config, root_rel)}
  {render_pro_modal(config)}
  <script>
    window.MARGINPILOT_DATA = {embedded_data};
    window.MARGINPILOT_PAGE = {embedded_ctx};
  </script>
  <script src="{root_rel}assets/app.js"></script>
</body>
</html>
"""


def render_directory(seo_pages: list, guides: list, root_rel: str) -> str:
    grouped = {}
    for p in seo_pages:
        grouped.setdefault(p["category"], []).append(p)

    blocks = []
    for cat, items in grouped.items():
        cards = "\n".join(
            f'<a class="link-card" href="{root_rel}{esc(item["slug"])}/index.html">'
            f'<strong>{esc(item["h1"])}</strong>'
            f'<span>{esc(item["meta_description"][:110])}...</span></a>'
            for item in items
        )
        blocks.append(f'<h3 style="margin:18px 0 10px;font-size:1rem;color:var(--text-soft);">{esc(cat)}</h3><div class="link-grid">{cards}</div>')

    if guides:
        g_cards = "\n".join(
            f'<a class="link-card" href="{root_rel}guides/{esc(g["slug"])}/index.html">'
            f'<strong>{esc(g["title"])}</strong>'
            f'<span>Published {esc(g.get("date", ""))} • {esc(g.get("summary", "")[:95])}</span></a>'
            for g in guides
        )
        blocks.append(f'<h3 style="margin:18px 0 10px;font-size:1rem;color:var(--text-soft);">Latest Margin Guides</h3><div class="link-grid">{g_cards}</div>')

    return f"""
<section id="directory" class="section">
  <div class="section-head">
    <div>
      <h2>Complete 2026 E-Commerce Calculator Directory</h2>
      <p>Pre-configured calculators, cross-channel comparisons, and niche unit-economics models.</p>
    </div>
  </div>
  {''.join(blocks)}
</section>
"""


def build_site():
    config = load_json(DATA_DIR / ".." / "config.json")
    platforms_doc = load_json(DATA_DIR / "platforms.json")
    platforms = platforms_doc["platforms"]
    seo_pages = load_json(DATA_DIR / "seo_pages.json")

    guides_dir = DATA_DIR / "guides"
    guides = []
    if guides_dir.exists():
        for gf in sorted(guides_dir.glob("*.json"), reverse=True):
            guides.append(load_json(gf))

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    (DIST_DIR / "assets").mkdir(parents=True, exist_ok=True)
    shutil.copy2(SRC_DIR / "styles.css", DIST_DIR / "assets" / "styles.css")
    shutil.copy2(SRC_DIR / "app.js", DIST_DIR / "assets" / "app.js")

    sitemap_urls = []
    site_url = config["brand"]["site_url"].rstrip("/")
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    # 1. Homepage
    home_body = f"""
<section class="hero">
  <span class="hero-kicker">Updated for 2026 Marketplace Fees</span>
  <h1>Calculate True E-Commerce Profit, Fees &amp; Break-Even ROAS in Seconds</h1>
  <p class="lead">
    Free unit-economics suite for Shopify, Etsy, Amazon FBA, eBay, TikTok Shop, and Print-on-Demand sellers.
    Compare channels side by side, solve your daily profit target, and audit bulk SKU catalogs.
  </p>
</section>
{render_calculator_section(config, platforms)}
{render_directory(seo_pages, guides, "")}
"""
    home_html = render_page_shell(
        config,
        platforms,
        title=f"{config['brand']['name']} — {config['brand']['tagline']}",
        meta_desc="Free 2026 e-commerce profit, fee, and break-even ROAS calculator for Shopify, Etsy, Amazon FBA, eBay, TikTok Shop, and Print-on-Demand sellers.",
        canonical_path="",
        root_rel="",
        active_nav="home",
        body_html=home_body,
        page_ctx={"defaultPlatform": "shopify", "overrides": {}},
    )
    (DIST_DIR / "index.html").write_text(home_html, encoding="utf-8")
    sitemap_urls.append((f"{site_url}/", "1.0", now_iso))

    # 2. Programmatic SEO Calculator Pages
    for page in seo_pages:
        slug = page["slug"].strip("/")
        depth = len(slug.split("/"))
        root_rel = "../" * depth
        out_dir = DIST_DIR / slug
        out_dir.mkdir(parents=True, exist_ok=True)

        faqs = page.get("faqs", [])
        faq_html = ""
        if faqs:
            items = "\n".join(
                f'<details class="faq-item" open><summary>{esc(f["q"])}</summary><p>{esc(f["a"])}</p></details>'
                for f in faqs
            )
            faq_html = f'<section class="section card"><h2 style="margin:0 0 8px;font-size:1.2rem;">Frequently Asked Questions</h2>{items}</section>'

        related = [p for p in seo_pages if p["slug"] != page["slug"]][:6]
        rel_cards = "\n".join(
            f'<a class="link-card" href="{root_rel}{esc(r["slug"])}/index.html"><strong>{esc(r["h1"])}</strong><span>{esc(r["category"])}</span></a>'
            for r in related
        )

        body_html = f"""
<section class="hero">
  <div class="breadcrumb">
    <a href="{root_rel}index.html">Home</a> <span>/</span>
    <span>{esc(page['category'])}</span>
  </div>
  <h1>{esc(page['h1'])}</h1>
  <p class="lead">{esc(page['lead'])}</p>
</section>
{render_calculator_section(config, platforms)}
{faq_html}
<section class="section">
  <div class="section-head"><div><h2>Related Profit Calculators</h2></div></div>
  <div class="link-grid">{rel_cards}</div>
</section>
"""
        page_html = render_page_shell(
            config,
            platforms,
            title=page["title"],
            meta_desc=page["meta_description"],
            canonical_path=f"{slug}/",
            root_rel=root_rel,
            active_nav=page["default_platform"],
            body_html=body_html,
            page_ctx={"defaultPlatform": page["default_platform"], "overrides": page.get("overrides", {})},
            extra_schema=build_faq_schema(faqs),
        )
        (out_dir / "index.html").write_text(page_html, encoding="utf-8")
        sitemap_urls.append((f"{site_url}/{slug}/", "0.8", now_iso))

    # 3. Auto-Published Guides
    for g in guides:
        slug = g["slug"].strip("/")
        root_rel = "../../"
        out_dir = DIST_DIR / "guides" / slug
        out_dir.mkdir(parents=True, exist_ok=True)
        sections_html = "\n".join(
            f"<h2>{esc(s['heading'])}</h2><p>{esc(s['body'])}</p>" for s in g.get("sections", [])
        )
        body_html = f"""
<section class="hero">
  <div class="breadcrumb">
    <a href="{root_rel}index.html">Home</a> <span>/</span> <span>Guides</span>
  </div>
  <h1>{esc(g['title'])}</h1>
  <p class="lead">{esc(g.get('summary', ''))}</p>
  <p class="small-note" style="margin-top:8px;">Updated {esc(g.get('date', now_iso))}</p>
</section>
<article class="card prose">
  {sections_html}
</article>
<section class="section">
  <div class="section-head"><div><h2>Run Your Own Numbers Below</h2></div></div>
  {render_calculator_section(config, platforms)}
</section>
"""
        g_html = render_page_shell(
            config,
            platforms,
            title=f"{g['title']} — {config['brand']['name']}",
            meta_desc=g.get("summary", g["title"]),
            canonical_path=f"guides/{slug}/",
            root_rel=root_rel,
            active_nav=g.get("default_platform", "shopify"),
            body_html=body_html,
            page_ctx={"defaultPlatform": g.get("default_platform", "shopify"), "overrides": g.get("overrides", {})},
            extra_schema=build_faq_schema(g.get("faqs", [])),
        )
        (out_dir / "index.html").write_text(g_html, encoding="utf-8")
        sitemap_urls.append((f"{site_url}/guides/{slug}/", "0.7", g.get("date", now_iso)))

    # 4. Sitemap & Robots & RSS
    sitemap_items = "\n".join(
        f"  <url><loc>{esc(u)}</loc><lastmod>{lm}</lastmod><priority>{prio}</priority></url>"
        for u, prio, lm in sitemap_urls
    )
    sitemap_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{sitemap_items}
</urlset>
"""
    (DIST_DIR / "sitemap.xml").write_text(sitemap_xml, encoding="utf-8")

    robots_txt = f"User-agent: *\nAllow: /\nSitemap: {site_url}/sitemap.xml\n"
    (DIST_DIR / "robots.txt").write_text(robots_txt, encoding="utf-8")

    rss_items = []
    for g in guides[:15]:
        link = f"{site_url}/guides/{g['slug']}/"
        rss_items.append(
            f"<item><title>{esc(g['title'])}</title><link>{esc(link)}</link>"
            f"<guid>{esc(link)}</guid><description>{esc(g.get('summary', ''))}</description></item>"
        )
    for p in seo_pages[:10]:
        link = f"{site_url}/{p['slug']}/"
        rss_items.append(
            f"<item><title>{esc(p['h1'])}</title><link>{esc(link)}</link>"
            f"<guid>{esc(link)}</guid><description>{esc(p['meta_description'])}</description></item>"
        )
    rss_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>{esc(config['brand']['name'])} — E-Commerce Margin Guides</title>
    <link>{esc(site_url)}/</link>
    <description>{esc(config['brand']['tagline'])}</description>
    {''.join(rss_items)}
  </channel>
</rss>
"""
    (DIST_DIR / "rss.xml").write_text(rss_xml, encoding="utf-8")
    print(f"Built MarginPilot successfully: 1 homepage + {len(seo_pages)} SEO calculators + {len(guides)} guides -> {DIST_DIR}")


if __name__ == "__main__":
    build_site()
