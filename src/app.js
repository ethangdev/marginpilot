(function () {
  "use strict";

  const DATA = window.MARGINPILOT_DATA || {};
  const CONFIG = DATA.config || {};
  const PLATFORMS = DATA.platforms || {};
  const PAGE_CTX = window.MARGINPILOT_PAGE || { defaultPlatform: "shopify" };

  const STORAGE_KEY_PRO = "marginpilot_pro_license_v1";
  const STORAGE_KEY_THEME = "marginpilot_theme_v1";

  const state = {
    platformId: PAGE_CTX.defaultPlatform || "shopify",
    presetId: null,
    salePrice: 49,
    shippingCharged: 0,
    cogs: 12.5,
    shippingCost: 5.5,
    adCpa: 14,
    fulfillmentFee: 0,
    returnRatePct: 3,
    dailyUnits: 6,
    dailyProfitGoal: 100,
    isPro: false,
    licenseKey: "",
    bulkRows: []
  };

  // Sample SKUs for instant demo of the Bulk SKU Profitability Auditor
  const SAMPLE_SKUS = [
    { sku: "TSHIRT-BLK-M", platform: "pod", price: 29.99, shipCharged: 4.99, cogs: 10.85, shipCost: 4.75, adCpa: 3.5, fulfillment: 0 },
    { sku: "CANDLE-SOY-8OZ", platform: "etsy", price: 24.00, shipCharged: 4.50, cogs: 5.40, shipCost: 4.90, adCpa: 2.2, fulfillment: 0 },
    { sku: "LED-DESK-LAMP", platform: "amazon_fba", price: 36.99, shipCharged: 0, cogs: 8.50, shipCost: 1.25, adCpa: 6.2, fulfillment: 5.40 },
    { sku: "MATCHA-WHISK-SET", platform: "shopify", price: 48.00, shipCharged: 0, cogs: 11.00, shipCost: 5.20, adCpa: 14.5, fulfillment: 0 },
    { sku: "HAIR-SERUM-30ML", platform: "tiktok_shop", price: 26.99, shipCharged: 0, cogs: 4.80, shipCost: 4.60, adCpa: 1.5, fulfillment: 0 },
    { sku: "VINTAGE-JACKET", platform: "ebay", price: 68.00, shipCharged: 9.00, cogs: 22.00, shipCost: 8.20, adCpa: 0, fulfillment: 0 }
  ];

  function fmtCurrency(n) {
    if (!Number.isFinite(n)) return "$0.00";
    const sign = n < 0 ? "-" : "";
    return sign + "$" + Math.abs(n).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  function fmtPct(n) {
    if (!Number.isFinite(n)) return "0.0%";
    return n.toFixed(1) + "%";
  }

  function getPreset(platformId, presetId) {
    const p = PLATFORMS[platformId] || Object.values(PLATFORMS)[0];
    if (!p) return { referral_pct: 0, payment_pct: 2.9, fixed_fee: 0.3, listing_fee: 0, monthly_fee: 0, extra_pct: 0 };
    return p.presets.find((x) => x.id === presetId) || p.presets[0];
  }

  function calculateUnitEconomics(input, platformId, presetId) {
    const preset = getPreset(platformId, presetId);
    const grossRevenue = Math.max(0, input.salePrice + input.shippingCharged);
    const referralFee = grossRevenue * (preset.referral_pct / 100);
    const paymentFee = grossRevenue * (preset.payment_pct / 100) + preset.fixed_fee;
    const extraFee = grossRevenue * (preset.extra_pct / 100);
    const listingFee = preset.listing_fee || 0;
    const totalPlatformFees = referralFee + paymentFee + extraFee + listingFee;

    const returnAllowance = grossRevenue * ((input.returnRatePct || 0) / 100);
    const totalProductAndShip = input.cogs + input.shippingCost + (input.fulfillmentFee || 0);
    const profitBeforeAds = grossRevenue - totalPlatformFees - totalProductAndShip - returnAllowance;
    const netProfit = profitBeforeAds - input.adCpa;

    const netMarginPct = grossRevenue > 0 ? (netProfit / grossRevenue) * 100 : 0;
    const totalCost = totalProductAndShip + totalPlatformFees + input.adCpa + returnAllowance;
    const roiPct = totalCost > 0 ? (netProfit / totalCost) * 100 : 0;

    // Break-even ROAS = Revenue / Profit Before Ads (i.e. 1 / contribution margin before ads)
    const breakEvenRoas = profitBeforeAds > 0 ? grossRevenue / profitBeforeAds : Infinity;
    const maxCpa = Math.max(0, profitBeforeAds);
    const currentRoas = input.adCpa > 0 ? grossRevenue / input.adCpa : Infinity;

    const monthlyOverhead = preset.monthly_fee || 0;
    const dailyProfit = netProfit * input.dailyUnits - monthlyOverhead / 30;
    const monthlyProfit = netProfit * input.dailyUnits * 30 - monthlyOverhead;
    const annualProfit = monthlyProfit * 12;

    return {
      preset,
      grossRevenue,
      referralFee,
      paymentFee,
      extraFee,
      listingFee,
      totalPlatformFees,
      returnAllowance,
      totalProductAndShip,
      profitBeforeAds,
      netProfit,
      netMarginPct,
      roiPct,
      breakEvenRoas,
      maxCpa,
      currentRoas,
      monthlyOverhead,
      dailyProfit,
      monthlyProfit,
      annualProfit
    };
  }

  function loadProState() {
    try {
      const saved = localStorage.getItem(STORAGE_KEY_PRO);
      if (saved) {
        const parsed = JSON.parse(saved);
        if (parsed && parsed.key) {
          state.isPro = true;
          state.licenseKey = parsed.key;
        }
      }
    } catch (_) {}
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    try { localStorage.setItem(STORAGE_KEY_THEME, theme); } catch (_) {}
    const btn = document.getElementById("themeToggle");
    if (btn) btn.textContent = theme === "light" ? "Dark Mode" : "Light Mode";
  }

  function initTheme() {
    let theme = "dark";
    try {
      theme = localStorage.getItem(STORAGE_KEY_THEME) || "dark";
    } catch (_) {}
    applyTheme(theme);
    const btn = document.getElementById("themeToggle");
    if (btn) {
      btn.addEventListener("click", () => {
        const cur = document.documentElement.getAttribute("data-theme") || "dark";
        applyTheme(cur === "dark" ? "light" : "dark");
      });
    }
  }

  function loadPlatformDefaults(platformId, overrides) {
    const p = PLATFORMS[platformId];
    if (!p) return;
    state.platformId = platformId;
    const d = Object.assign({}, p.defaults, overrides || {});
    state.presetId = d.preset_id || p.presets[0].id;
    state.salePrice = Number(d.sale_price);
    state.shippingCharged = Number(d.shipping_charged);
    state.cogs = Number(d.cogs);
    state.shippingCost = Number(d.shipping_cost);
    state.adCpa = Number(d.ad_cpa);
    state.fulfillmentFee = Number(d.fulfillment_fee || 0);
    state.returnRatePct = Number(d.return_rate_pct || 0);
    state.dailyUnits = Number(d.daily_units || 6);
    syncInputsFromState();
  }

  function syncInputsFromState() {
    const p = PLATFORMS[state.platformId];
    if (!p) return;

    document.querySelectorAll(".platform-tab").forEach((el) => {
      el.classList.toggle("active", el.dataset.platform === state.platformId);
    });

    const presetSelect = document.getElementById("presetSelect");
    if (presetSelect) {
      presetSelect.innerHTML = p.presets
        .map((pr) => `<option value="${pr.id}" ${pr.id === state.presetId ? "selected" : ""}>${pr.label}</option>`)
        .join("");
    }

    const setVal = (id, v) => {
      const el = document.getElementById(id);
      if (el) el.value = v;
    };
    setVal("salePrice", state.salePrice);
    setVal("shippingCharged", state.shippingCharged);
    setVal("cogs", state.cogs);
    setVal("shippingCost", state.shippingCost);
    setVal("adCpa", state.adCpa);
    setVal("fulfillmentFee", state.fulfillmentFee);
    setVal("returnRatePct", state.returnRatePct);
    setVal("dailyUnits", state.dailyUnits);
    setVal("dailyProfitGoal", state.dailyProfitGoal);

    const notesEl = document.getElementById("platformFeeNotes");
    if (notesEl && p.fee_notes) {
      notesEl.innerHTML = p.fee_notes.map((n) => `<li>${n}</li>`).join("");
    }

    renderAffiliateCard(p.affiliate_key);
  }

  function renderAffiliateCard(affiliateKey) {
    const card = document.getElementById("affiliateCard");
    if (!card || !CONFIG.affiliates) return;
    const aff = CONFIG.affiliates[affiliateKey] || CONFIG.affiliates.shopify;
    if (!aff) return;
    card.innerHTML = `
      <span class="aff-badge">${aff.badge}</span>
      <h3 style="margin:0 0 6px;font-size:1.08rem;">${aff.title}</h3>
      <p style="margin:0 0 14px;color:var(--text-muted);font-size:0.9rem;">${aff.description}</p>
      <a class="btn btn-primary" href="${aff.url}" target="_blank" rel="sponsored noopener noreferrer">${aff.cta} &rarr;</a>
      <p class="small-note" style="margin:10px 0 0;">Partner recommendation. Using our link helps keep MarginPilot free.</p>
    `;
  }

  function renderCalculator() {
    const res = calculateUnitEconomics(state, state.platformId, state.presetId);
    const isPos = res.netProfit >= 0;

    const kpiProfit = document.getElementById("kpiNetProfit");
    const kpiProfitBox = document.getElementById("kpiNetProfitBox");
    if (kpiProfit) {
      kpiProfit.textContent = fmtCurrency(res.netProfit);
      kpiProfit.className = "kpi-value " + (isPos ? "pos" : "neg");
    }
    if (kpiProfitBox) {
      kpiProfitBox.className = "kpi-box " + (isPos ? "highlight-pos" : "highlight-neg");
    }

    const setText = (id, text, cls) => {
      const el = document.getElementById(id);
      if (!el) return;
      el.textContent = text;
      if (cls) el.className = cls;
    };

    setText("kpiMargin", fmtPct(res.netMarginPct), "kpi-value " + (res.netMarginPct >= 20 ? "pos" : res.netMarginPct >= 0 ? "warn" : "neg"));
    setText("kpiRoas", Number.isFinite(res.breakEvenRoas) ? res.breakEvenRoas.toFixed(2) + "x" : "N/A");
    setText("kpiMaxCpa", "Max CPA: " + fmtCurrency(res.maxCpa));
    setText("kpiMonthly", fmtCurrency(res.monthlyProfit), "kpi-value " + (res.monthlyProfit >= 0 ? "pos" : "neg"));
    setText("kpiDaily", fmtCurrency(res.dailyProfit) + "/day net");
    setText("kpiFees", fmtCurrency(res.totalPlatformFees));
    setText("kpiFeePct", res.grossRevenue > 0 ? fmtPct((res.totalPlatformFees / res.grossRevenue) * 100) + " of order" : "0%");
    setText("kpiRoi", fmtPct(res.roiPct));

    // Stacked bar percentages
    const rev = Math.max(res.grossRevenue, 0.01);
    const pct = (v) => Math.max(0, Math.min(100, (v / rev) * 100));
    const setW = (id, v) => {
      const el = document.getElementById(id);
      if (el) el.style.width = pct(v).toFixed(2) + "%";
    };
    setW("barCogs", state.cogs);
    setW("barShip", state.shippingCost + state.fulfillmentFee);
    setW("barFees", res.totalPlatformFees + res.returnAllowance);
    setW("barAds", state.adCpa);
    if (res.netProfit >= 0) {
      setW("barProfit", res.netProfit);
      setW("barLoss", 0);
    } else {
      setW("barProfit", 0);
      setW("barLoss", Math.abs(res.netProfit));
    }

    // Breakdown table
    const tb = document.getElementById("breakdownBody");
    if (tb) {
      tb.innerHTML = `
        <tr><td>Gross Order Revenue (Item + Shipping Charged)</td><td>${fmtCurrency(res.grossRevenue)}</td></tr>
        <tr><td>Product COGS</td><td>-${fmtCurrency(state.cogs)}</td></tr>
        <tr><td>Shipping + FBA/3PL Fulfillment</td><td>-${fmtCurrency(state.shippingCost + state.fulfillmentFee)}</td></tr>
        <tr><td>Marketplace &amp; Payment Fees (${res.preset.label})</td><td>-${fmtCurrency(res.totalPlatformFees)}</td></tr>
        <tr><td>Returns / Shrinkage Allowance (${state.returnRatePct}%)</td><td>-${fmtCurrency(res.returnAllowance)}</td></tr>
        <tr><td>Ad Spend / CPA</td><td>-${fmtCurrency(state.adCpa)}</td></tr>
        <tr class="total-row">
          <td>Net Profit Per Order</td>
          <td class="${isPos ? "pos" : "neg"}">${fmtCurrency(res.netProfit)} (${fmtPct(res.netMarginPct)})</td>
        </tr>
      `;
    }

    // Goal Solver ($100/day default)
    const goal = Math.max(1, state.dailyProfitGoal || 100);
    const neededDailyProfit = goal + res.monthlyOverhead / 30;
    if (res.netProfit > 0) {
      const unitsPerDay = Math.ceil(neededDailyProfit / res.netProfit);
      const dailyRev = unitsPerDay * res.grossRevenue;
      const dailyAdBudget = unitsPerDay * state.adCpa;
      setText("goalUnits", unitsPerDay + " orders/day");
      setText("goalRevenue", fmtCurrency(dailyRev) + "/day");
      setText("goalAdBudget", fmtCurrency(dailyAdBudget) + "/day");
    } else {
      setText("goalUnits", "Raise price or cut cost");
      setText("goalRevenue", "Unprofitable");
      setText("goalAdBudget", "Fix unit margin first");
    }

    renderCrossChannelTable();
    renderSensitivityMatrix();
  }

  function renderCrossChannelTable() {
    const tbody = document.getElementById("compareBody");
    if (!tbody) return;
    const rows = Object.values(PLATFORMS).map((p) => {
      const preset = p.presets[0];
      const fbaFul = p.id === "amazon_fba" ? Math.max(state.fulfillmentFee, preset.default_fulfillment || 4.75) : state.fulfillmentFee;
      const shipCost = p.id === "amazon_fba" ? Math.min(state.shippingCost, 1.25) : state.shippingCost;
      const r = calculateUnitEconomics(
        Object.assign({}, state, { fulfillmentFee: fbaFul, shippingCost: shipCost }),
        p.id,
        preset.id
      );
      return { platform: p, result: r };
    });

    const maxProfit = Math.max(...rows.map((x) => x.result.netProfit));
    tbody.innerHTML = rows
      .map(({ platform, result }) => {
        const isWinner = result.netProfit === maxProfit && maxProfit > 0;
        return `
          <tr class="${isWinner ? "winner-row" : ""}">
            <td><strong>${platform.name}</strong>${isWinner ? '<span class="winner-pill">Highest Profit</span>' : ""}</td>
            <td>${fmtCurrency(result.totalPlatformFees)}</td>
            <td>${Number.isFinite(result.breakEvenRoas) ? result.breakEvenRoas.toFixed(2) + "x" : "N/A"}</td>
            <td class="${result.netProfit >= 0 ? "pos" : "neg"}"><strong>${fmtCurrency(result.netProfit)}</strong></td>
            <td>${fmtPct(result.netMarginPct)}</td>
            <td class="${result.monthlyProfit >= 0 ? "pos" : "neg"}">${fmtCurrency(result.monthlyProfit)}/mo</td>
          </tr>
        `;
      })
      .join("");
  }

  function renderSensitivityMatrix() {
    const table = document.getElementById("sensitivityTable");
    if (!table) return;
    const priceFactors = [0.85, 0.92, 1.0, 1.08, 1.18];
    const cpaFactors = [0.6, 0.85, 1.0, 1.25, 1.5];

    let html = `<thead><tr><th>Price \\ Ad CPA</th>`;
    cpaFactors.forEach((cf) => {
      const cpa = state.adCpa > 0 ? state.adCpa * cf : cf * 5;
      html += `<th>${fmtCurrency(cpa)}</th>`;
    });
    html += `</tr></thead><tbody>`;

    priceFactors.forEach((pf) => {
      const testPrice = Math.max(1, state.salePrice * pf);
      html += `<tr><th>${fmtCurrency(testPrice)}</th>`;
      cpaFactors.forEach((cf) => {
        const cpa = state.adCpa > 0 ? state.adCpa * cf : cf * 5;
        const r = calculateUnitEconomics(
          Object.assign({}, state, { salePrice: testPrice, adCpa: cpa }),
          state.platformId,
          state.presetId
        );
        let cls = "cell-loss";
        if (r.netMarginPct >= 25) cls = "cell-great";
        else if (r.netMarginPct >= 12) cls = "cell-ok";
        else if (r.netProfit >= 0) cls = "cell-tight";
        html += `<td class="${cls}">${fmtCurrency(r.netProfit)}<br><span style="font-size:0.72rem;opacity:0.85;">${fmtPct(r.netMarginPct)}</span></td>`;
      });
      html += `</tr>`;
    });
    html += `</tbody>`;
    table.innerHTML = html;
  }

  function renderBulkAudit(rows) {
    state.bulkRows = rows;
    const tbody = document.getElementById("bulkAuditBody");
    const summary = document.getElementById("bulkSummary");
    if (!tbody) return;

    const visibleRows = state.isPro ? rows : rows.slice(0, 3);
    let totalProfit = 0;
    let losers = 0;

    const computed = visibleRows.map((row) => {
      const plat = PLATFORMS[row.platform] ? row.platform : "shopify";
      const r = calculateUnitEconomics(
        {
          salePrice: row.price,
          shippingCharged: row.shipCharged,
          cogs: row.cogs,
          shippingCost: row.shipCost,
          adCpa: row.adCpa,
          fulfillmentFee: row.fulfillment,
          returnRatePct: 3,
          dailyUnits: 5
        },
        plat,
        PLATFORMS[plat].presets[0].id
      );
      totalProfit += r.netProfit;
      if (r.netProfit < 0) losers++;
      return { row, platName: PLATFORMS[plat].short_name, r };
    });

    tbody.innerHTML = computed
      .map(({ row, platName, r }) => {
        const status =
          r.netProfit < 0
            ? '<span class="neg">Losing Money</span>'
            : r.netMarginPct < 15
            ? '<span class="warn">Thin Margin</span>'
            : '<span class="pos">Healthy</span>';
        return `
          <tr>
            <td><strong>${row.sku}</strong></td>
            <td>${platName}</td>
            <td>${fmtCurrency(row.price)}</td>
            <td>${fmtCurrency(r.totalPlatformFees)}</td>
            <td class="${r.netProfit >= 0 ? "pos" : "neg"}"><strong>${fmtCurrency(r.netProfit)}</strong></td>
            <td>${fmtPct(r.netMarginPct)}</td>
            <td>${Number.isFinite(r.breakEvenRoas) ? r.breakEvenRoas.toFixed(2) + "x" : "N/A"}</td>
            <td>${status}</td>
          </tr>
        `;
      })
      .join("");

    if (summary) {
      const hiddenCount = rows.length - visibleRows.length;
      summary.innerHTML = `Audited <strong>${visibleRows.length}</strong> SKUs (${losers} unprofitable) • Avg unit profit: <strong>${fmtCurrency(
        visibleRows.length ? totalProfit / visibleRows.length : 0
      )}</strong>${hiddenCount > 0 ? ` • <span class="warn">${hiddenCount} more SKUs locked — unlock Pro to audit unlimited SKUs &amp; export CSV</span>` : ""}`;
    }
  }

  function parseCsvText(text) {
    const lines = text.trim().split(/\r?\n/).filter(Boolean);
    if (lines.length < 2) return [];
    const out = [];
    for (let i = 1; i < lines.length; i++) {
      const cols = lines[i].split(",").map((s) => s.trim());
      if (cols.length < 5) continue;
      out.push({
        sku: cols[0] || `SKU-${i}`,
        platform: (cols[1] || "shopify").toLowerCase(),
        price: parseFloat(cols[2]) || 0,
        shipCharged: parseFloat(cols[3]) || 0,
        cogs: parseFloat(cols[4]) || 0,
        shipCost: parseFloat(cols[5]) || 0,
        adCpa: parseFloat(cols[6]) || 0,
        fulfillment: parseFloat(cols[7]) || 0
      });
    }
    return out;
  }

  function exportAuditCsv() {
    if (!state.isPro) {
      openProModal();
      return;
    }
    const header = ["SKU", "Platform", "Price", "PlatformFees", "NetProfit", "NetMarginPct", "BreakEvenROAS"];
    const lines = [header.join(",")];
    state.bulkRows.forEach((row) => {
      const plat = PLATFORMS[row.platform] ? row.platform : "shopify";
      const r = calculateUnitEconomics(
        {
          salePrice: row.price,
          shippingCharged: row.shipCharged,
          cogs: row.cogs,
          shippingCost: row.shipCost,
          adCpa: row.adCpa,
          fulfillmentFee: row.fulfillment,
          returnRatePct: 3,
          dailyUnits: 5
        },
        plat,
        PLATFORMS[plat].presets[0].id
      );
      lines.push([
        row.sku,
        plat,
        row.price.toFixed(2),
        r.totalPlatformFees.toFixed(2),
        r.netProfit.toFixed(2),
        r.netMarginPct.toFixed(1),
        Number.isFinite(r.breakEvenRoas) ? r.breakEvenRoas.toFixed(2) : "N/A"
      ].join(","));
    });
    const blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8;" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "marginpilot-sku-audit.csv";
    a.click();
  }

  function updateProUI() {
    const badge = document.getElementById("headerProBadge");
    if (badge) {
      badge.textContent = state.isPro ? "PRO UNLOCKED" : "GET PRO (" + (CONFIG.monetization?.pro_price_display || "$29") + ")";
      badge.className = "pro-badge" + (state.isPro ? " unlocked" : "");
    }
    const lockBanner = document.getElementById("proLockBanner");
    if (lockBanner) {
      lockBanner.style.display = state.isPro ? "none" : "flex";
    }
    const csvInput = document.getElementById("csvFileInput");
    if (csvInput) csvInput.disabled = !state.isPro;

    renderBulkAudit(state.bulkRows.length ? state.bulkRows : SAMPLE_SKUS);
  }

  function openProModal() {
    const m = document.getElementById("proModal");
    if (m) m.classList.add("open");
  }
  function closeProModal() {
    const m = document.getElementById("proModal");
    if (m) m.classList.remove("open");
  }

  async function verifyLicenseKey(key) {
    const cleaned = (key || "").trim();
    const statusEl = document.getElementById("licenseStatus");
    if (!cleaned) {
      if (statusEl) statusEl.textContent = "Please enter a license key.";
      return;
    }

    const demoKey = CONFIG.monetization?.demo_license_key || "MP-DEMO-2026";
    if (cleaned.toUpperCase() === demoKey.toUpperCase()) {
      state.isPro = true;
      state.licenseKey = cleaned;
      localStorage.setItem(STORAGE_KEY_PRO, JSON.stringify({ key: cleaned, mode: "demo" }));
      if (statusEl) statusEl.innerHTML = '<span class="pos">Pro unlocked! Full Bulk SKU Auditor &amp; CSV export active.</span>';
      updateProUI();
      setTimeout(closeProModal, 900);
      return;
    }

    // Live Lemon Squeezy validation
    const provider = CONFIG.monetization?.license_provider || "lemonsqueezy";
    if (statusEl) statusEl.textContent = "Validating license key...";
    try {
      if (provider === "lemonsqueezy") {
        const resp = await fetch(CONFIG.monetization.lemonsqueezy_validate_url, {
          method: "POST",
          headers: { Accept: "application/json", "Content-Type": "application/x-www-form-urlencoded" },
          body: new URLSearchParams({ license_key: cleaned })
        });
        const json = await resp.json();
        if (json && json.valid) {
          state.isPro = true;
          state.licenseKey = cleaned;
          localStorage.setItem(STORAGE_KEY_PRO, JSON.stringify({ key: cleaned, mode: "live" }));
          if (statusEl) statusEl.innerHTML = '<span class="pos">License verified! MarginPilot Pro unlocked.</span>';
          updateProUI();
          setTimeout(closeProModal, 900);
          return;
        }
      }
      if (statusEl) statusEl.innerHTML = '<span class="neg">Invalid or inactive license key. Use ' + demoKey + ' to preview Pro.</span>';
    } catch (err) {
      if (statusEl) statusEl.innerHTML = '<span class="neg">Could not reach license server. Check internet connection or test with ' + demoKey + '.</span>';
    }
  }

  function bindEvents() {
    document.querySelectorAll(".platform-tab").forEach((btn) => {
      btn.addEventListener("click", () => {
        loadPlatformDefaults(btn.dataset.platform);
        renderCalculator();
      });
    });

    const presetSelect = document.getElementById("presetSelect");
    if (presetSelect) {
      presetSelect.addEventListener("change", (e) => {
        state.presetId = e.target.value;
        const preset = getPreset(state.platformId, state.presetId);
        if (preset && typeof preset.default_fulfillment === "number") {
          state.fulfillmentFee = preset.default_fulfillment;
          const fEl = document.getElementById("fulfillmentFee");
          if (fEl) fEl.value = state.fulfillmentFee;
        }
        renderCalculator();
      });
    }

    const bindNum = (id, field) => {
      const el = document.getElementById(id);
      if (!el) return;
      el.addEventListener("input", () => {
        state[field] = parseFloat(el.value) || 0;
        renderCalculator();
      });
    };
    bindNum("salePrice", "salePrice");
    bindNum("shippingCharged", "shippingCharged");
    bindNum("cogs", "cogs");
    bindNum("shippingCost", "shippingCost");
    bindNum("adCpa", "adCpa");
    bindNum("fulfillmentFee", "fulfillmentFee");
    bindNum("returnRatePct", "returnRatePct");
    bindNum("dailyUnits", "dailyUnits");
    bindNum("dailyProfitGoal", "dailyProfitGoal");

    document.querySelectorAll("[data-open-pro]").forEach((el) => {
      el.addEventListener("click", (e) => {
        e.preventDefault();
        openProModal();
      });
    });
    const closeBtn = document.getElementById("closeProModal");
    if (closeBtn) closeBtn.addEventListener("click", closeProModal);

    const activateBtn = document.getElementById("activateLicenseBtn");
    if (activateBtn) {
      activateBtn.addEventListener("click", () => {
        const input = document.getElementById("licenseKeyInput");
        verifyLicenseKey(input ? input.value : "");
      });
    }

    const exportBtn = document.getElementById("exportCsvBtn");
    if (exportBtn) exportBtn.addEventListener("click", exportAuditCsv);

    const csvInput = document.getElementById("csvFileInput");
    if (csvInput) {
      csvInput.addEventListener("change", (e) => {
        const file = e.target.files && e.target.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = () => {
          const parsed = parseCsvText(String(reader.result || ""));
          if (parsed.length) renderBulkAudit(parsed);
        };
        reader.readAsText(file);
      });
    }

    const nlForm = document.getElementById("newsletterForm");
    if (nlForm) {
      nlForm.addEventListener("submit", (e) => {
        const action = CONFIG.monetization?.newsletter_action_url || "";
        if (!action) {
          e.preventDefault();
          const msg = document.getElementById("newsletterMsg");
          if (msg) msg.innerHTML = '<span class="pos">Subscribed locally! Connect your free Beehiiv/Buttondown form URL in config.json to collect live leads.</span>';
        }
      });
    }
  }

  function init() {
    initTheme();
    loadProState();
    loadPlatformDefaults(PAGE_CTX.defaultPlatform || "shopify", PAGE_CTX.overrides || {});
    bindEvents();
    renderCalculator();
    updateProUI();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
