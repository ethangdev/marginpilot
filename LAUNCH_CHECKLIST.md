# MarginPilot — $0 Launch Checklist (15 Minutes to Live)

Everything is built, tested, and ready to run on **$0/month free tiers**. Only plug in the accounts below so revenue goes directly to you.

---

## Step 1: Go Live for $0 (GitHub Pages + Automated Daily SEO)
1. Create a free public repository named `marginpilot` on GitHub (leave it empty—no README).
2. From PowerShell, `cd` into the project folder and push (Git is already initialized and committed here):
   ```powershell
   cd C:\Users\Baba\.gemini\antigravity\scratch\marginpilot
   git remote add origin https://github.com/YOUR_USERNAME/marginpilot.git
   git push -u origin main
   ```
3. In GitHub repo **Settings → Pages → Build and deployment**, set **Source** to **GitHub Actions**.
4. Your site will deploy automatically to `https://YOUR_USERNAME.github.io/marginpilot/`.
5. Update `"site_url"` in `config.json` with your live URL and push.

---

## Step 2: Turn On Payments ($29 Pro Sales -> Your Bank)
1. Create a free **Lemon Squeezy** (recommended, handles global sales tax/VAT + auto-generates license keys) or **Gumroad** account ($0/mo; they take a small fee only when you make a sale).
2. Create a new Digital Product:
   - **Name:** `MarginPilot Pro + 2026 Master Seller Workbook`
   - **Price:** `$29` (one-time)
   - **File upload:** Upload `pro_kit_release/MarginPilot-Pro-Toolkit-v1.zip`
   - **License Keys:** Turn **ON** "Generate license keys" (Lemon Squeezy automatically validates against the endpoint already wired into MarginPilot!).
3. Copy your checkout link and paste it into `config.json` -> `monetization.checkout_url`.

---

## Step 3: Plug In High-Ticket Affiliate Links (2nd Revenue Stream)
Sign up free (all $0 to join) and replace the placeholder URLs in `config.json` -> `affiliates`:
- **Shopify Affiliate Program** (up to $150/referral)
- **Printify Affiliate Program** (recurring commission on POD merchants)
- **A2X / Helium 10 / Pirate Ship** partner links

---

## Step 4: Activate Full AI Daily Autopilot (Optional, $0 Free Tier)
1. Get a free API key from **Google AI Studio** (`GEMINI_API_KEY`).
2. In your GitHub repo **Settings → Secrets and variables → Actions**, add:
   - `GEMINI_API_KEY`: Your free Gemini key (writes fresh daily SEO guides automatically).
   - `NOTIFY_WEBHOOK_URL` *(optional)*: A Discord/Slack webhook URL to receive each day's newly published URL + ready-to-post Reddit/X/Pinterest copy every morning at 8 AM EST.
3. Submit your live `sitemap.xml` once to **Google Search Console** and **Bing Webmaster Tools** (both free) so Google indexes all 25+ calculators and every daily guide automatically.

---

## Step 5: Optional Zero-Touch Social Distribution ($0)
Connect your live `rss.xml` URL (`https://YOUR_USERNAME.github.io/marginpilot/rss.xml`) to **Buffer** (free tier), **dlvr.it**, or **Make.com** (free tier) to automatically share every newly published guide to X, Pinterest, and LinkedIn without manual work.
