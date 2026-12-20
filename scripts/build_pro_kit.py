#!/usr/bin/env python3
"""
Builds the downloadable MarginPilot Pro Toolkit ($29 digital product):
1. MarginPilot_Master_Profit_Workbook_2026.xlsx (Genuine 4-sheet Excel/Google Sheets workbook with live formulas!)
2. sample_sku_catalog.csv (Ready-to-upload template for MarginPilot Pro Bulk SKU Auditor)
3. 2026_Ecommerce_Margin_Playbook.md (Actionable margin & ROAS optimization guide)
4. Packages everything into pro_kit_release/MarginPilot-Pro-Toolkit-v1.zip for instant Lemon Squeezy / Gumroad upload.
"""
import csv
import xml.sax.saxutils as saxutils
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "pro_kit_release"


def col_letter(idx: int) -> str:
    res = ""
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        res = chr(65 + rem) + res
    return res


def make_sheet_xml(rows: list) -> str:
    """
    rows: list of lists. Each cell can be:
      - tuple ("f", formula_str) -> Excel formula cell
      - int / float -> numeric cell
      - str -> inline string cell
    """
    row_xml = []
    for r_idx, row in enumerate(rows, start=1):
        cells = []
        for c_idx, val in enumerate(row, start=1):
            ref = f"{col_letter(c_idx)}{r_idx}"
            style = ' s="1"' if r_idx == 1 else ""
            if isinstance(val, tuple) and val[0] == "f":
                formula = saxutils.escape(val[1])
                cells.append(f'<c r="{ref}"{style}><f>{formula}</f></c>')
            elif isinstance(val, (int, float)):
                cells.append(f'<c r="{ref}"{style}><v>{val}</v></c>')
            else:
                text = saxutils.escape(str(val))
                cells.append(f'<c r="{ref}" t="inlineStr"{style}><is><t>{text}</t></is></c>')
        row_xml.append(f'<row r="{r_idx}">{"".join(cells)}</row>')

    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        "<sheetData>"
        + "".join(row_xml)
        + "</sheetData></worksheet>"
    )


def create_master_xlsx(path: Path):
    # Tab 1: SKU Master Calculator with live Excel formulas
    sku_rows = [
        [
            "SKU", "Platform", "Sale Price", "Shipping Charged", "COGS", "Shipping Cost",
            "Fulfillment Fee", "Fee %", "Fixed Fee", "Ad CPA",
            "Gross Revenue", "Platform Fees", "Profit Before Ads", "Net Profit",
            "Net Margin %", "Break-Even ROAS", "Orders/Day for $100/Day"
        ],
        [
            "TSHIRT-BLK-M", "Etsy POD", 28.99, 4.99, 10.85, 4.75, 0, 0.095, 0.45, 3.00,
            ("f", "C2+D2"), ("f", "K2*H2+I2"), ("f", "K2-E2-F2-G2-L2"), ("f", "M2-J2"),
            ("f", "IF(K2>0,N2/K2,0)"), ("f", "IF(M2>0,K2/M2,0)"), ("f", "IF(N2>0,ROUNDUP(100/N2,0),0)")
        ],
        [
            "CANDLE-SOY-8OZ", "Etsy", 26.00, 5.99, 5.80, 6.20, 0, 0.095, 0.45, 2.50,
            ("f", "C3+D3"), ("f", "K3*H3+I3"), ("f", "K3-E3-F3-G3-L3"), ("f", "M3-J3"),
            ("f", "IF(K3>0,N3/K3,0)"), ("f", "IF(M3>0,K3/M3,0)"), ("f", "IF(N3>0,ROUNDUP(100/N3,0),0)")
        ],
        [
            "LED-DESK-LAMP", "Amazon FBA", 36.99, 0.00, 8.50, 1.25, 5.40, 0.15, 0.00, 6.00,
            ("f", "C4+D4"), ("f", "K4*H4+I4"), ("f", "K4-E4-F4-G4-L4"), ("f", "M4-J4"),
            ("f", "IF(K4>0,N4/K4,0)"), ("f", "IF(M4>0,K4/M4,0)"), ("f", "IF(N4>0,ROUNDUP(100/N4,0),0)")
        ],
        [
            "MATCHA-KIT", "Shopify Basic", 49.00, 0.00, 12.00, 5.50, 0.00, 0.029, 0.30, 14.00,
            ("f", "C5+D5"), ("f", "K5*H5+I5"), ("f", "K5-E5-F5-G5-L5"), ("f", "M5-J5"),
            ("f", "IF(K5>0,N5/K5,0)"), ("f", "IF(M5>0,K5/M5,0)"), ("f", "IF(N5>0,ROUNDUP(100/N5,0),0)")
        ],
        [
            "HAIR-SERUM-30ML", "TikTok Shop 15% Aff", 29.99, 0.00, 5.20, 4.60, 0.00, 0.21, 0.00, 1.50,
            ("f", "C6+D6"), ("f", "K6*H6+I6"), ("f", "K6-E6-F6-G6-L6"), ("f", "M6-J6"),
            ("f", "IF(K6>0,N6/K6,0)"), ("f", "IF(M6>0,K6/M6,0)"), ("f", "IF(N6>0,ROUNDUP(100/N6,0),0)")
        ],
        [
            "PORTFOLIO TOTAL / AVG", "", ("f", "AVERAGE(C2:C6)"), ("f", "AVERAGE(D2:D6)"),
            ("f", "AVERAGE(E2:E6)"), ("f", "AVERAGE(F2:F6)"), ("f", "AVERAGE(G2:G6)"), "", "", ("f", "AVERAGE(J2:J6)"),
            ("f", "AVERAGE(K2:K6)"), ("f", "AVERAGE(L2:L6)"), ("f", "AVERAGE(M2:M6)"), ("f", "AVERAGE(N2:N6)"),
            ("f", "AVERAGE(O2:O6)"), ("f", "AVERAGE(P2:P6)"), ("f", "AVERAGE(Q2:Q6)")
        ],
    ]

    # Tab 2: Channel Comparison Matrix
    channel_rows = [
        ["Channel", "Referral %", "Payment %", "Fixed Fee", "Monthly Fee", "Test Sale Price", "Test COGS", "Test Ship/FBA", "Test Ad CPA", "Net Profit/Unit", "Monthly Net (10/day)"],
        ["Shopify Basic", 0.0, 0.029, 0.30, 39.00, 45.00, 11.00, 5.50, 12.00, ("f", "F2-(F2*(B2+C2)+D2)-G2-H2-I2"), ("f", "J2*300-E2")],
        ["Etsy Standard", 0.065, 0.03, 0.45, 0.00, 45.00, 11.00, 5.50, 4.00, ("f", "F3-(F3*(B3+C3)+D3)-G3-H3-I3"), ("f", "J3*300-E3")],
        ["Amazon FBA", 0.15, 0.0, 0.00, 39.99, 45.00, 11.00, 6.20, 6.00, ("f", "F4-(F4*(B4+C4)+D4)-G4-H4-I4"), ("f", "J4*300-E4")],
        ["eBay Standard", 0.136, 0.0, 0.40, 0.00, 45.00, 11.00, 5.50, 0.00, ("f", "F5-(F5*(B5+C5)+D5)-G5-H5-I5"), ("f", "J5*300-E5")],
        ["TikTok Shop (10% Aff)", 0.16, 0.0, 0.00, 0.00, 45.00, 11.00, 5.50, 2.00, ("f", "F6-(F6*(B6+C6)+D6)-G6-H6-I6"), ("f", "J6*300-E6")],
    ]

    # Tab 3: ROAS Ad Scaling Planner
    roas_rows = [
        ["Daily Ad Budget", "Target ROAS", "Expected Daily Revenue", "Contribution Margin %", "Daily Gross Profit", "Daily Net Profit", "Monthly Net Profit"],
        [50, 2.0, ("f", "A2*B2"), 0.62, ("f", "C2*D2"), ("f", "E2-A2"), ("f", "F2*30")],
        [100, 2.2, ("f", "A3*B3"), 0.62, ("f", "C3*D3"), ("f", "E3-A3"), ("f", "F3*30")],
        [200, 2.4, ("f", "A4*B4"), 0.62, ("f", "C4*D4"), ("f", "E4-A4"), ("f", "F4*30")],
        [350, 2.3, ("f", "A5*B5"), 0.62, ("f", "C5*D5"), ("f", "E5-A5"), ("f", "F5*30")],
        [500, 2.1, ("f", "A6*B6"), 0.62, ("f", "C6*D6"), ("f", "E6-A6"), ("f", "F6*30")],
    ]

    # Tab 4: Monthly P&L Tracker
    pl_rows = [
        ["Month", "Gross Revenue", "COGS & Shipping", "Platform Fees", "Ad Spend", "Software & Fixed", "Net Profit", "Net Margin %"],
        ["Month 1", 4500, 1350, 420, 900, 95, ("f", "B2-C2-D2-E2-F2"), ("f", "IF(B2>0,G2/B2,0)")],
        ["Month 2", 7200, 2160, 670, 1450, 95, ("f", "B3-C3-D3-E3-F3"), ("f", "IF(B3>0,G3/B3,0)")],
        ["Month 3", 11500, 3450, 1050, 2200, 120, ("f", "B4-C4-D4-E4-F4"), ("f", "IF(B4>0,G4/B4,0)")],
        ["Quarter Total", ("f", "SUM(B2:B4)"), ("f", "SUM(C2:C4)"), ("f", "SUM(D2:D4)"), ("f", "SUM(E2:E4)"), ("f", "SUM(F2:F4)"), ("f", "SUM(G2:G4)"), ("f", "IF(B5>0,G5/B5,0)")],
    ]

    sheets = [
        ("SKU_Calculator", make_sheet_xml(sku_rows)),
        ("Channel_Comparison", make_sheet_xml(channel_rows)),
        ("ROAS_Ad_Planner", make_sheet_xml(roas_rows)),
        ("Monthly_PL_Tracker", make_sheet_xml(pl_rows)),
    ]

    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
        + "".join(
            f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            for i in range(1, len(sheets) + 1)
        )
        + "</Types>"
    )

    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        "</Relationships>"
    )

    wb_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(
            f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>'
            for i in range(1, len(sheets) + 1)
        )
        + f'<Relationship Id="rId{len(sheets)+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        + "</Relationships>"
    )

    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
        + "".join(
            f'<sheet name="{name}" sheetId="{i}" r:id="rId{i}"/>'
            for i, (name, _) in enumerate(sheets, start=1)
        )
        + "</sheets></workbook>"
    )

    styles_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<fonts count="2">'
        '<font><sz val="11"/><name val="Calibri"/></font>'
        '<font><b/><sz val="11"/><name val="Calibri"/></font>'
        "</fonts>"
        '<fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>'
        '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        '<cellXfs count="2">'
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
        '<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
        "</cellXfs>"
        "</styleSheet>"
    )

    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("xl/workbook.xml", workbook_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", wb_rels)
        zf.writestr("xl/styles.xml", styles_xml)
        for i, (_, xml_content) in enumerate(sheets, start=1):
            zf.writestr(f"xl/worksheets/sheet{i}.xml", xml_content)


def build_pro_kit():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    xlsx_path = OUT_DIR / "MarginPilot_Master_Profit_Workbook_2026.xlsx"
    csv_path = OUT_DIR / "sample_sku_catalog.csv"
    playbook_path = OUT_DIR / "2026_Ecommerce_Margin_Playbook.md"
    zip_path = OUT_DIR / "MarginPilot-Pro-Toolkit-v1.zip"

    create_master_xlsx(xlsx_path)

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sku", "platform", "price", "shipping_charged", "cogs", "shipping_cost", "ad_cpa", "fulfillment_fee"])
        w.writerow(["TSHIRT-BLK-M", "pod", 29.99, 4.99, 10.85, 4.75, 3.50, 0])
        w.writerow(["HOODIE-NAVY-L", "pod", 49.99, 6.99, 21.50, 7.40, 4.50, 0])
        w.writerow(["CANDLE-SOY-8OZ", "etsy", 26.00, 5.99, 5.80, 6.20, 2.50, 0])
        w.writerow(["LED-DESK-LAMP", "amazon_fba", 36.99, 0, 8.50, 1.25, 6.00, 5.40])
        w.writerow(["MATCHA-WHISK-SET", "shopify", 49.00, 0, 12.00, 5.50, 14.00, 0])
        w.writerow(["HAIR-SERUM-30ML", "tiktok_shop", 29.99, 0, 5.20, 4.60, 1.50, 0])
        w.writerow(["VINTAGE-JACKET", "ebay", 68.00, 9.00, 22.00, 8.20, 0, 0])

    playbook_path.write_text(
        """# 2026 E-Commerce Margin & Break-Even ROAS Playbook

## 1. The 3 Levers That Double Net Profit Without More Traffic
1. **Bundle to Dilute Shipping & Fixed Fees:** Moving AOV from $26 to $54 via a 2-pack cuts shipping-as-%-of-revenue nearly in half and lifts net margin by 8–14 points.
2. **Audit Break-Even ROAS Per SKU:** Never use one blended ROAS target across your store. Use the `SKU_Calculator` tab and the MarginPilot Pro Bulk CSV Auditor to pause ads on SKUs with Break-Even ROAS > 2.0x.
3. **Channel Arbitrage:** Acquire first-time buyers where organic search intent lives (Etsy, Amazon, TikTok Shop), and convert repeat buyers onto Shopify where processing is 2.9% + $0.30 instead of 10%–35%.

## 2. How to Use Your Pro Toolkit
- **Excel / Google Sheets:** Open `MarginPilot_Master_Profit_Workbook_2026.xlsx` in Excel or import into Google Sheets (`File -> Import`). All 4 tabs contain live formulas.
- **Web App Bulk Auditor:** Click **GET PRO** inside MarginPilot, paste your license key, and upload `sample_sku_catalog.csv` (or your exported Shopify/Etsy catalog formatted to match the 8 columns).
""",
        encoding="utf-8",
    )

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(xlsx_path, xlsx_path.name)
        zf.write(csv_path, csv_path.name)
        zf.write(playbook_path, playbook_path.name)

    print(f"Built MarginPilot Pro Toolkit -> {zip_path} ({zip_path.stat().st_size} bytes)")


if __name__ == "__main__":
    build_pro_kit()
