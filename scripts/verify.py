#!/usr/bin/env python3
"""End-to-end verification of MarginPilot static build, SEO assets, and Pro XLSX workbook."""
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"


def verify():
    html_files = list(DIST.rglob("*.html"))
    assert len(html_files) >= 26, f"Expected >=26 HTML files, got {len(html_files)}"

    broken = []
    jsonld_count = 0
    for f in html_files:
        text = f.read_text(encoding="utf-8")
        assert "<title>" in text and 'name="description"' in text, f"Missing SEO tags in {f}"
        for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', text, re.S):
            json.loads(m.group(1))
            jsonld_count += 1
        for m in re.finditer(r'(?:href|src)="([^"]+)"', text):
            url = m.group(1)
            if url.startswith(("http://", "https://", "#", "mailto:")):
                continue
            clean = url.split("#")[0]
            if not clean:
                continue
            target = (f.parent / clean).resolve()
            if not target.exists():
                broken.append((str(f.relative_to(ROOT)), url))

    assert not broken, f"Broken relative links found: {broken[:10]}"

    sm = ET.fromstring((DIST / "sitemap.xml").read_text(encoding="utf-8"))
    rss = ET.fromstring((DIST / "rss.xml").read_text(encoding="utf-8"))
    assert len(list(sm)) == len(html_files), f"Sitemap count {len(list(sm))} != HTML count {len(html_files)}"
    assert rss.find("channel") is not None, "Invalid RSS feed"

    xlsx = ROOT / "pro_kit_release" / "MarginPilot_Master_Profit_Workbook_2026.xlsx"
    assert xlsx.exists(), "Missing Pro XLSX workbook"
    formula_count = 0
    with zipfile.ZipFile(xlsx, "r") as zf:
        for name in zf.namelist():
            if name.endswith((".xml", ".rels")):
                root = ET.fromstring(zf.read(name))
                if "worksheets/sheet" in name:
                    formula_count += len(root.findall(".//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}f"))
    assert formula_count > 30, f"Expected >30 live Excel formulas, got {formula_count}"

    zip_bundle = ROOT / "pro_kit_release" / "MarginPilot-Pro-Toolkit-v1.zip"
    assert zip_bundle.exists(), "Missing Pro toolkit zip"
    with zipfile.ZipFile(zip_bundle, "r") as zf:
        bundle_files = zf.namelist()
        assert len(bundle_files) == 3, f"Expected 3 files in Pro zip, got {bundle_files}"

    print(
        f"ALL CHECKS PASSED: {len(html_files)} HTML pages, {jsonld_count} valid JSON-LD schemas, "
        f"0 broken links, valid sitemap.xml & rss.xml, XLSX validated with {formula_count} live Excel formulas."
    )


if __name__ == "__main__":
    verify()
