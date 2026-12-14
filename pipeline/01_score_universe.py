#!/usr/bin/env python3
"""
Step 1: Unbiased Global REIT Quantitative Scoring Engine (36 REITs across 9 Markets).

Evaluates EVERY REIT on equal footing for a Saudi Arabia resident (0% local tax):
  1. After-WHT Net DPU Yield = gross_yield * (1 - wht_pct / 100)
  2. Total Return Score = Net DPU Yield + 3Y FFO Growth + 3Y Annualized P/NAV Mean-Reversion (capped)
  3. Balance Sheet & Rate-Shock Resilience = Gearing, Interest Coverage (ICR), Fixed-Rate Debt %, Occupancy
  4. Sector Macro Fit (Q4 Stagflation / High Rates: Data Centers, Logistics, Necessity Retail, Healthcare > Office)
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UNIVERSE_PATH = ROOT / "config" / "reit_universe.json"
OUTPUTS_DIR = ROOT / "outputs"

SECTOR_Q4_FIT = {
    "Data Centers": 100.0,
    "Industrial / Data Centers": 96.0,
    "Data Centers / Logistics / Office": 90.0,
    "Industrial / Logistics": 90.0,
    "Digital Towers": 88.0,
    "Self-Storage": 85.0,
    "Healthcare / Senior Housing": 88.0,
    "Healthcare (NHS-Backed)": 84.0,
    "Necessity Retail / Logistics": 86.0,
    "Suburban Necessity Retail": 84.0,
    "Experiential Net Lease": 80.0,
    "Net Lease Retail": 78.0,
    "Prime Retail": 76.0,
    "Residential": 78.0,
    "Retail Parks / Campuses": 74.0,
    "Prime Retail / Office": 72.0,
    "Flagship Retail": 68.0,
    "Diversified": 68.0,
    "Diversified Saudi": 64.0,
    "Diversified Saudi / Global": 60.0,
    "Office / Industrial": 58.0,
    "Prime Office": 54.0,
}


def _clamp(x: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, x))


def score_reit(r: dict) -> dict:
    net_yield_pct = round(r["gross_yield_pct"] * (1.0 - r["wht_pct"] / 100.0), 2)
    wht_drag_bps = round((r["gross_yield_pct"] - net_yield_pct) * 100.0, 1)

    # Annualized P/NAV mean-reversion upside (assuming 40% gap closure over 3 years, capped at +8%/yr, floor -4%/yr)
    nav_gap = (1.0 / r["p_nav"] - 1.0) * 100.0
    nav_reversion_ann_pct = round(_clamp(nav_gap * 0.40 / 3.0, -4.0, 8.0), 2)

    est_after_tax_total_return_pct = round(net_yield_pct + r["ffo_growth_3y_pct"] + nav_reversion_ann_pct, 2)

    # Pillar 1: After-Tax Total Return & Valuation (40%)
    tr_score = _clamp((est_after_tax_total_return_pct - 4.0) / 11.0 * 100.0)
    pffo_score = _clamp((26.0 - r["p_ffo"]) / 16.0 * 100.0)
    val_tr_pillar = round(0.68 * tr_score + 0.32 * pffo_score, 1)

    # Pillar 2: Balance Sheet & Rate-Shock Resilience (30%)
    gear_score = _clamp((52.0 - r["gearing_pct"]) / 34.0 * 100.0)
    icr_score = _clamp((r["icr"] - 2.0) / 6.0 * 100.0)
    fixed_score = _clamp((r["fixed_debt_pct"] - 55.0) / 42.0 * 100.0)
    occ_score = _clamp((r["occupancy_pct"] - 85.0) / 15.0 * 100.0)
    balance_pillar = round(0.35 * gear_score + 0.30 * icr_score + 0.20 * fixed_score + 0.15 * occ_score, 1)

    # Pillar 3: After-WHT Cash Yield + Growth Quality (15%)
    yield_growth_pillar = round(
        0.50 * _clamp(net_yield_pct / 7.5 * 100.0) + 0.50 * _clamp(r["ffo_growth_3y_pct"] / 11.0 * 100.0), 1
    )

    # Pillar 4: Q4 Macro & Sector Fit (15%)
    sector_pillar = SECTOR_Q4_FIT.get(r["sector"], 70.0)

    composite = round(
        0.40 * val_tr_pillar + 0.30 * balance_pillar + 0.15 * yield_growth_pillar + 0.15 * sector_pillar, 2
    )

    return {
        **r,
        "net_yield_pct": net_yield_pct,
        "wht_drag_bps": wht_drag_bps,
        "nav_reversion_ann_pct": nav_reversion_ann_pct,
        "est_after_tax_total_return_pct": est_after_tax_total_return_pct,
        "val_tr_pillar": val_tr_pillar,
        "balance_pillar": balance_pillar,
        "yield_growth_pillar": yield_growth_pillar,
        "sector_pillar": sector_pillar,
        "composite_score": composite,
    }


def run_scoring(universe_path: Path = UNIVERSE_PATH) -> dict:
    raw = json.loads(universe_path.read_text(encoding="utf-8"))
    scored = sorted((score_reit(r) for r in raw["reits"]), key=lambda x: x["composite_score"], reverse=True)
    for idx, item in enumerate(scored, 1):
        item["rank"] = idx

    # Country summary
    by_country = {}
    for s in scored:
        c = s["country"]
        by_country.setdefault(c, []).append(s)
    country_summary = {
        c: {
            "count": len(items),
            "avg_score": round(sum(i["composite_score"] for i in items) / len(items), 1),
            "top_ticker": items[0]["ticker"],
            "top_score": items[0]["composite_score"],
            "wht_pct": items[0]["wht_pct"],
        }
        for c, items in sorted(by_country.items(), key=lambda kv: max(i["composite_score"] for i in kv[1]), reverse=True)
    }

    out = {
        "metadata": raw["metadata"],
        "universe_count": len(scored),
        "country_summary": country_summary,
        "ranked_reits": scored,
    }
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUTS_DIR / "scored_reits.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out


if __name__ == "__main__":
    res = run_scoring()
    print(f"Scored {res['universe_count']} Global REITs across {len(res['country_summary'])} markets.")
    print("\nTop 15 Global REITs (Unbiased After-WHT Total Return + Balance Sheet + Q4 Fit):")
    for r in res["ranked_reits"][:15]:
        print(
            f"  #{r['rank']:2d} {r['ticker']:9s} ({r['country']:5s}) | Score {r['composite_score']:5.1f} | "
            f"NetYld {r['net_yield_pct']:4.2f}% (WHT {r['wht_pct']:4.1f}%) | FFOg {r['ffo_growth_3y_pct']:4.1f}% | "
            f"P/NAV {r['p_nav']:.2f}x | Gear {r['gearing_pct']:4.1f}% | ICR {r['icr']:4.1f}x | {r['sector']}"
        )
