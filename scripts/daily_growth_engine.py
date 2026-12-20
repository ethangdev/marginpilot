#!/usr/bin/env python3
"""
MarginPilot Daily Automated Growth Engine.
Runs on a daily GitHub Actions cron (or locally) at $0/month:
1. Picks the next unpublished SEO guide from data/content_queue.json.
2. Generates a structured, data-accurate SEO guide (via free-tier Gemini API if GEMINI_API_KEY is set,
   or deterministic fee-backed builder if running offline / keyless).
3. Saves guide to data/guides/<slug>.json and rebuilds the static site + sitemap.xml + rss.xml.
4. Generates a daily multi-channel distribution pack (Reddit, X/Twitter, Pinterest, Newsletter blurb)
   in automation/outbox/YYYY-MM-DD/social_pack.md.
5. Optionally sends a notification to NOTIFY_WEBHOOK_URL (Discord/Slack webhook).
"""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
GUIDES_DIR = DATA_DIR / "guides"
OUTBOX_DIR = ROOT / "automation" / "outbox"


def load_json(p: Path):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(p: Path, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)


def generate_with_gemini(topic: dict, platform: dict, api_key: str) -> dict | None:
    prompt = (
        f"Write a concise, practical, accurate 2026 e-commerce seller guide as strict JSON.\n"
        f"Title: {topic['title']}\n"
        f"Target keyword: {topic['target_keyword']}\n"
        f"Platform context: {json.dumps(platform)}\n"
        f"Return ONLY valid JSON with keys: summary (1 sentence), "
        f"sections (array of 4 objects with heading and body paragraphs, 70-110 words each, concrete dollar examples), "
        f"faqs (array of 2 objects with q and a), "
        f"social (object with x_post, reddit_post, pinterest_desc)."
    )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.4},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
            text = raw["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(text)
    except Exception as exc:
        print(f"[warn] Gemini API fallback triggered: {exc}", file=sys.stderr)
        return None


def generate_deterministic(topic: dict, platform: dict) -> dict:
    d = platform["defaults"]
    preset = platform["presets"][0]
    rev = d["sale_price"] + d["shipping_charged"]
    fees = rev * ((preset["referral_pct"] + preset["payment_pct"] + preset["extra_pct"]) / 100.0) + preset["fixed_fee"] + preset["listing_fee"]
    profit_before_ads = rev - fees - d["cogs"] - d["shipping_cost"] - d.get("fulfillment_fee", 0)
    net_profit = profit_before_ads - d["ad_cpa"]
    be_roas = (rev / profit_before_ads) if profit_before_ads > 0 else 0
    units_for_100 = max(1, int((100 + preset["monthly_fee"] / 30.0) // max(net_profit, 0.5)) + 1)

    return {
        "summary": f"Exact 2026 {platform['name']} fee math, break-even ROAS benchmarks, and pricing guardrails for {topic['target_keyword']}.",
        "sections": [
            {
                "heading": f"1. Current 2026 {platform['name']} Fee Reality",
                "body": (
                    f"{platform['summary']} On a typical ${rev:.2f} order under the {preset['label']} tier, "
                    f"platform and payment fees alone remove ${fees:.2f} ({(fees / rev * 100):.1f}% of gross order value) "
                    f"before product COGS (${d['cogs']:.2f}), shipping (${d['shipping_cost']:.2f}), or ads."
                ),
            },
            {
                "heading": "2. Break-Even ROAS & Max Target CPA Math",
                "body": (
                    f"After subtracting COGS, shipping, fulfillment, and platform fees, this benchmark order leaves "
                    f"${profit_before_ads:.2f} in contribution profit before ad spend. That sets your hard Break-Even ROAS at "
                    f"{be_roas:.2f}x and your absolute ceiling CPA at ${profit_before_ads:.2f}. Any ad set above that CPA loses cash on every click."
                ),
            },
            {
                "heading": "3. How Many Daily Orders Equal $100/Day Net Profit",
                "body": (
                    f"At an ad CPA of ${d['ad_cpa']:.2f}, net profit settles at ${net_profit:.2f} per order. "
                    f"Hitting $100/day net profit (~$3,000/month) requires roughly {units_for_100} orders per day. "
                    f"Raising average order value with 2-pack bundles or trimming COGS by $1.50 cuts that required daily order volume significantly."
                ),
            },
            {
                "heading": "4. Actionable Margin Checklist",
                "body": (
                    f"Audit every SKU individually rather than relying on blended store averages. "
                    f"Test a 10% price increase or shipping spread adjustment in the interactive calculator below, "
                    f"and compare {platform['name']} side by side with Shopify, Etsy, Amazon FBA, and TikTok Shop."
                ),
            },
        ],
        "faqs": [
            {
                "q": f"What is a safe net profit margin on {platform['name']} in 2026?",
                "a": f"Most resilient {platform['name']} sellers target 20%–30% net profit margin after all fees, shipping, return reserves, and ads.",
            },
            {
                "q": f"How do I quickly test multiple {platform['name']} SKUs at once?",
                "a": "Use the MarginPilot Bulk CSV SKU Profitability Auditor below to flag negative-margin items and export an audited sheet in seconds.",
            },
        ],
        "social": {
            "x_post": (
                f"Most {platform['name']} sellers miscalculate fees by 5–12%.\n\n"
                f"On a ${rev:.2f} order:\n"
                f"- Platform fees: -${fees:.2f}\n"
                f"- Profit before ads: ${profit_before_ads:.2f}\n"
                f"- Break-Even ROAS: {be_roas:.2f}x\n"
                f"- Orders/day for $100/day net: ~{units_for_100}\n\n"
                f"Run your exact SKU free -> {{URL}}"
            ),
            "reddit_post": (
                f"Title: I ran the exact 2026 {platform['name']} fee & break-even ROAS math — here's the benchmark breakdown\n\n"
                f"Seeing a lot of confusion on {topic['target_keyword']}. Using current 2026 rates ({preset['label']}), "
                f"a ${rev:.2f} order carries ${fees:.2f} in fees, leaving ${profit_before_ads:.2f} before ads (Break-Even ROAS: {be_roas:.2f}x). "
                f"Full breakdown + free no-signup calculator here if useful: {{URL}}"
            ),
            "pinterest_desc": (
                f"{topic['title']} | Free 2026 {platform['name']} Profit & Fee Calculator. "
                f"Check net margin, break-even ROAS, and orders needed for $100/day: {{URL}}"
            ),
        },
    }


def notify_webhook(webhook_url: str, title: str, live_url: str, x_post: str):
    payload = {"content": f"**MarginPilot Daily Auto-Publish**\nNew Guide: **{title}**\nURL: {live_url}\n\nReady-to-post snippet:\n```\n{x_post}\n```"}
    req = urllib.request.Request(
        webhook_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "MarginPilotBot/1.0"},
        method="POST",
    )
    try:
        urllib.request.urlopen(req, timeout=15)
    except Exception as exc:
        print(f"[warn] Webhook notify skipped: {exc}", file=sys.stderr)


def main():
    config = load_json(ROOT / "config.json")
    platforms = load_json(DATA_DIR / "platforms.json")["platforms"]
    queue_path = DATA_DIR / "content_queue.json"
    queue = load_json(queue_path)

    next_item = next((item for item in queue if not item.get("published")), None)
    if not next_item:
        print("All queued topics are published! Add more topics to data/content_queue.json.")
        return

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    platform = platforms[next_item["platform"]]
    api_key = os.environ.get(config["automation"]["gemini_api_key_env"], "").strip()

    content = generate_with_gemini(next_item, platform, api_key) if api_key else None
    mode = "gemini" if content else "deterministic"
    if not content:
        content = generate_deterministic(next_item, platform)

    guide_doc = {
        "slug": next_item["slug"],
        "title": next_item["title"],
        "date": today,
        "default_platform": next_item["platform"],
        "summary": content["summary"],
        "sections": content["sections"],
        "faqs": content.get("faqs", []),
        "overrides": {},
    }

    GUIDES_DIR.mkdir(parents=True, exist_ok=True)
    save_json(GUIDES_DIR / f"{next_item['slug']}.json", guide_doc)

    next_item["published"] = True
    next_item["published_date"] = today
    save_json(queue_path, queue)

    # Rebuild site
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build.py")], check=True)

    # Write daily social & newsletter distribution pack
    live_url = f"{config['brand']['site_url'].rstrip('/')}/guides/{next_item['slug']}/"
    social = content.get("social", {})
    x_post = str(social.get("x_post", "")).replace("{URL}", live_url)
    reddit_post = str(social.get("reddit_post", "")).replace("{URL}", live_url)
    pin_desc = str(social.get("pinterest_desc", "")).replace("{URL}", live_url)

    day_dir = OUTBOX_DIR / today
    day_dir.mkdir(parents=True, exist_ok=True)
    (day_dir / "social_pack.md").write_text(
        f"""# Daily Growth Distribution Pack — {today}

**Published Guide:** {next_item['title']}
**Live URL:** {live_url}
**Generation Mode:** {mode}

---

## X / Threads Post
{x_post}

---

## Reddit Value Post Draft (r/ecommerce, r/shopify, r/EtsySellers)
{reddit_post}

---

## Pinterest Pin Copy
{pin_desc}
""",
        encoding="utf-8",
    )

    webhook = os.environ.get(config["automation"]["webhook_url_env"], "").strip()
    if webhook:
        notify_webhook(webhook, next_item["title"], live_url, x_post)

    print(f"Published guide '{next_item['slug']}' ({mode}) and wrote outbox pack -> {day_dir}")


if __name__ == "__main__":
    main()
