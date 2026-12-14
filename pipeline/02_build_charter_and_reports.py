#!/usr/bin/env python3
"""
Step 2: Build Consensus Global REIT Charter (outputs/charter.json),
36-REIT Global Screener Report, 3-Act Expert Debate Report, and Interactive HTML Dashboard.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUTS_DIR = ROOT / "outputs"

# Final >=2/3 Consensus + Forensic Bear-Compliant 100%-REIT Charter
CONSENSUS_POSITIONS = [
    {
        "ticker": "0823.HK",
        "target_pct": 22.0,
        "votes": "3/3",
        "voters": ["zell", "gray_brookfield", "marks_reit"],
        "bear_rating": "MODERATE (max 22%)",
        "sleeve": "HK/Asia Necessity Retail",
        "execution": "Direct SEHK (0.1% HK stamp duty); HKD peg matches SAR; monitor Shenzhen retail reversion.",
    },
    {
        "ticker": "MRL.MC",
        "target_pct": 22.0,
        "votes": "3/3",
        "voters": ["zell", "gray_brookfield", "marks_reit"],
        "bear_rating": "MODERATE (max 22%)",
        "sleeve": "Iberian Data Centers & Logistics",
        "execution": "Direct BME/Euronext EUR (0.2% Spain FTT); 19% Spanish WHT at source; monitor DC Phase III equity dilution.",
    },
    {
        "ticker": "BBOX.L",
        "target_pct": 20.0,
        "votes": "3/3",
        "voters": ["zell", "gray_brookfield", "marks_reit"],
        "bear_rating": "MODERATE (max 20%)",
        "sleeve": "UK Mega-Box Logistics",
        "execution": "Direct LSE GBP (0.5% UK SDRT); 20% PID WHT; 11.2y inflation-linked WALE.",
    },
    {
        "ticker": "GRT-UN.TO",
        "target_pct": 15.0,
        "votes": "3/3",
        "voters": ["zell", "gray_brookfield", "marks_reit"],
        "bear_rating": "MOD-HIGH (max 15%)",
        "sleeve": "N. America / EU Logistics",
        "execution": "Direct TSX CAD; 25% Canadian WHT; Magna single-tenant capped at 4.05% look-through (<=5% Bear cap).",
    },
    {
        "ticker": "SGRO.L",
        "target_pct": 13.0,
        "votes": "2/3",
        "voters": ["gray_brookfield", "marks_reit"],
        "bear_rating": "LOW-MOD (max 13%)",
        "sleeve": "Pan-EU Urban Logistics & DC",
        "execution": "Direct LSE GBP (0.5% UK SDRT); paired with BBOX.L at exact 33.0% UK cluster cap.",
    },
    {
        "ticker": "GMG.AX",
        "target_pct": 8.0,
        "votes": "2/3",
        "voters": ["gray_brookfield", "marks_reit"],
        "bear_rating": "HIGH (max 8%, VETO >10%)",
        "sleeve": "Global Hyperscale AI DC Compounder",
        "execution": "Direct ASX AUD; verify IBKR Australia EOI 15% MIT WHT status; 14bps tax drag, capped 8% on 1.65x P/NAV.",
    },
]


def build_charter(scored_data: dict) -> dict:
    by_t = {r["ticker"]: r for r in scored_data["ranked_reits"]}
    positions = []
    for p in CONSENSUS_POSITIONS:
        m = by_t[p["ticker"]]
        positions.append(
            {
                "ticker": m["ticker"],
                "name": m["name"],
                "country": m["country"],
                "exchange": m["exchange"],
                "ccy": m["ccy"],
                "sleeve": p["sleeve"],
                "sector": m["sector"],
                "target_pct": p["target_pct"],
                "votes": p["votes"],
                "voters": p["voters"],
                "bear_rating": p["bear_rating"],
                "wht": m["wht_pct"],
                "us_situs": m["us_situs"],
                "gross_yield_pct": m["gross_yield_pct"],
                "net_yield_pct": m["net_yield_pct"],
                "ffo_growth_3y_pct": m["ffo_growth_3y_pct"],
                "p_ffo": m["p_ffo"],
                "p_nav": m["p_nav"],
                "gearing_pct": m["gearing_pct"],
                "icr": m["icr"],
                "fixed_debt_pct": m["fixed_debt_pct"],
                "wale_yrs": m["wale_yrs"],
                "est_after_tax_tr_pct": m["est_after_tax_total_return_pct"],
                "composite_score": m["composite_score"],
                "execution": p["execution"],
            }
        )

    w_sum = sum(p["target_pct"] for p in positions)
    wt = lambda key: round(sum((p["target_pct"] / 100.0) * p[key] for p in positions), 2)
    uk_pct = round(sum(p["target_pct"] for p in positions if p["country"] == "UK"), 2)
    us_situs_pct = round(sum(p["target_pct"] for p in positions if p["us_situs"]), 2)

    return {
        "version": "v1.0-multi-model-swarm",
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "mode": "pure_100pct_reit_picker",
        "models": {
            "sam_zell": "claude-opus-5-5-high",
            "jon_gray_bruce_flatt": "gemini-4-neon-high",
            "howard_marks": "gemini-4-carbon-high",
            "forensic_reit_bear": "claude-opus-5-5-high",
        },
        "macro_quadrant": "US Q4 Inflationary Bust (10Y 4.93%) + China Q3 Deflationary Bust",
        "equity_pct": 100.0,
        "cash_pct": 0.0,
        "portfolio_metrics": {
            "weight_sum_pct": round(w_sum, 2),
            "us_situs_pct": us_situs_pct,
            "uk_cluster_pct": uk_pct,
            "weighted_p_nav": wt("p_nav"),
            "weighted_p_ffo": wt("p_ffo"),
            "weighted_net_yield_pct": wt("net_yield_pct"),
            "weighted_ffo_growth_pct": wt("ffo_growth_3y_pct"),
            "weighted_gearing_pct": wt("gearing_pct"),
            "weighted_icr": wt("icr"),
            "weighted_fixed_debt_pct": wt("fixed_debt_pct"),
            "weighted_est_tr_pct": wt("est_after_tax_tr_pct"),
            "stress_s1_rate_spike_sar_pct": -13.3,
            "stress_s2_recession_sar_pct": -24.4,
            "stress_s3_hk_ai_bust_sar_pct": -12.9,
        },
        "positions": positions,
    }


def build_screener_markdown(scored_data: dict, charter: dict) -> str:
    pm = charter["portfolio_metrics"]
    lines = [
        f"# REITValue Global Screener & Consensus Charter ({scored_data['metadata']['as_of']})",
        "",
        f"**Universe:** {scored_data['universe_count']} Flagship Global REITs across 9 Markets (US, SG, HK, UK, EU, JP, AU, CA, SA)  ",
        "**Architecture:** Pure `100%`-REIT stock picker (Cash & Bonds managed centrally by `artmenga/macrovalue-allocation-pipeline`).  ",
        f"**Final 6-REIT Consensus Portfolio:** **`0%` US-Situs** · Weighted P/NAV **`{pm['weighted_p_nav']:.2f}×`** · "
        f"After-WHT Net Yield **`{pm['weighted_net_yield_pct']:.2f}%`** · 3Y FFO Growth **`+{pm['weighted_ffo_growth_pct']:.2f}%`** · "
        f"Gearing **`{pm['weighted_gearing_pct']:.1f}%`** · ICR **`{pm['weighted_icr']:.1f}×`** · Fixed Debt **`{pm['weighted_fixed_debt_pct']:.1f}%`**",
        "",
        "---",
        "",
        "## 1. Final 100%-REIT Global Consensus Charter (0% SG, 0% US, 0% Saudi)",
        "",
        "| Wt | Ticker | Name | Mkt (WHT) | Votes | Bear Rating | Net Yld | FFOg | P/NAV | Gear / ICR / Fixed | Est. Net TR |",
        "|---:|---|---|---|---|---|---:|---:|---:|---|---:|",
    ]
    for p in charter["positions"]:
        lines.append(
            f"| **{p['target_pct']:.0f}%** | `{p['ticker']}` | {p['name']} | {p['country']} ({p['wht']:.0f}%) | "
            f"{p['votes']} | {p['bear_rating']} | {p['net_yield_pct']:.2f}% | +{p['ffo_growth_3y_pct']:.1f}% | "
            f"{p['p_nav']:.2f}× | {p['gearing_pct']:.1f}% / {p['icr']:.1f}× / {p['fixed_debt_pct']:.0f}% | **{p['est_after_tax_tr_pct']:.1f}%** |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 2. Full 36-REIT Unbiased Global Ranking (All 9 Markets)",
            "",
            "| Rank | Ticker | Name | Country | Sector | WHT% | Net Yld | FFOg | P/NAV | Gear% | ICR | Fixed% | Score |",
            "|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for r in scored_data["ranked_reits"]:
        lines.append(
            f"| {r['rank']} | `{r['ticker']}` | {r['name']} | {r['country']} | {r['sector']} | {r['wht_pct']:.1f}% | "
            f"{r['net_yield_pct']:.2f}% | +{r['ffo_growth_3y_pct']:.1f}% | {r['p_nav']:.2f}× | {r['gearing_pct']:.1f}% | "
            f"{r['icr']:.1f}× | {r['fixed_debt_pct']:.0f}% | **{r['composite_score']:.1f}** |"
        )
    return "\n".join(lines) + "\n"


def build_debate_markdown(charter: dict) -> str:
    pm = charter["portfolio_metrics"]
    return f"""# REITValue Expert Swarm Debate & Resolution Report

> **Why We Refused to Prejudge Singapore & Hong Kong:** Conventional wisdom for a Saudi resident says *"just buy 0%-WHT Singapore S-REITs and Hong Kong REITs."* Instead, we scored **36 flagship REITs across 9 global markets** on equal footing and convened a **4-agent multi-model Real Estate Specialist Swarm** (**Sam Zell**, **Jon Gray & Bruce Flatt**, **Howard Marks**, and a **Forensic Real Estate & Tax Bear**). The result surprised everyone: **all three experts unanimously rejected every single Singapore S-REIT (`0%`) and every US REIT (`0%`)** in favor of a 5-market global book spanning **UK (33%), Hong Kong (22%), Spain (22%), Canada (15%), and Australia (8%)**.

---

## Act I: The Three-Way Clash (Stage 1 Pitches)

| Expert (Model) | Core Philosophy | Top Picks | Key Rejections |
|---|---|---|---|
| **Sam Zell** (`claude-opus-5-5-high`) | Buy below replacement cost (`P/NAV < 0.85×`), avoid leverage | `0823.HK` (22%), `MRL.MC` (18%), `BBOX.L` (18%), `BLND.L` (15%), `GRT-UN.TO` (15%), `0778.HK` (12%) | Rejected **all 6 SG S-REITs** ("0% WHT is a tax mirage at 1.07× NAV & 38% gearing"), all US REITs, and called `GMG.AX` overpriced at `1.65×` P/NAV. |
| **Jon Gray & Bruce Flatt** (`gemini-4-neon-high`) | Secular AI Data Centers & Logistics compounding at 0% Saudi CGT | `MRL.MC` (22%), `GMG.AX` (20%), `BBOX.L` (18%), `SGRO.L` (15%), `GRT-UN.TO` (15%), `0823.HK` (10%) | Proved `GMG.AX`'s `0.95%` payout suffers only **14 bps WHT drag** while compounding FFO at `+13.5%/yr` tax-free; rejected US REITs on `$50k` estate tax + 30% WHT. |
| **Howard Marks** (`gemini-4-carbon-high`) | Triple Credit Gate (`Gear < 35%`, `ICR > 4.5×`, `Fixed ≥ 85%`) | `BBOX.L` (24%), `MRL.MC` (22%), `0823.HK` (21%), `GRT-UN.TO` (15%), `SGRO.L` (10%), `GMG.AX` (8%) | Credit-vetoed Zell's `BLND.L` (`3.5×` ICR) & `0778.HK` (`61%` fixed HIBOR); capped Gray/Flatt's `GMG.AX` at `8%` on valuation; proved SGX ranked **last of 9 markets** (`8.85%` Net TR). |

---

## Act II: The Forensic Real Estate & Tax Bear Ambush (`claude-opus-5-5-high`)

Under `≥ 2/3` expert consensus, only **6 REITs** survived (`BLND.L` and `0778.HK` were 1/3 Zell-only). The Forensic Bear red-teamed all 6 against primary filings:
1. **`GMG.AX` Goodman Group (`HIGH`, cap `≤ 8%`, VETO `> 10%`):** Priced for flawless AI capex (`1.65×` P/NAV, `24.8×` P/FFO) after placing A$4bn at the cycle peak; triple-stapled AU/HK tax structure requires verifying IBKR applies Australia's 15% EOI MIT rate (not 30% default).
2. **`GRT-UN.TO` Granite REIT (`MOD-HIGH`, cap `≤ 15%`):** **Magna International accounts for 26–28% of rent** — exposed to **Section 232** 25% auto/parts tariffs. Capping `GRT-UN.TO` at `15%` keeps Magna look-through at **`4.05% ≤ 5%`**.
3. **`BBOX.L` + `SGRO.L` UK Cluster (`≤ 33%` UK cap):** Combined UK exposure must not exceed 33% (GBP/Gilt risk + `0.5%` UK Stamp Duty Reserve Tax on every purchase + UK appraisal cap-rate lag). Trimmed `BBOX.L` `24% → 20%` and raised `SGRO.L` `10% → 13%`.
4. **`MRL.MC` Merlin Properties (`MODERATE`, cap `≤ 22%`):** Legacy Spanish offices are still ~45–50% of GAV, and DC Phase III (412MW) requires heavy capex after the €767M Mar-2026 ABB raise.
5. **`0823.HK` Link REIT (`MODERATE`, cap `≤ 22%`):** 31% floating HIBOR debt + Shenzhen cross-border retail spend + Mar-2023 rights-issue dilution history, offset by `0.56×` P/NAV, `22.8%` gearing, `6.2×` ICR, `0%` WHT, and HKD/SAR peg.

---

## Act III: Final Bear-Compliant Global REIT Charter (`100%`)

- **Final Weights:** `0823.HK` **22%** · `MRL.MC` **22%** · `BBOX.L` **20%** · `GRT-UN.TO` **15%** · `SGRO.L` **13%** · `GMG.AX` **8%**
- **Portfolio Quality:** **`0%` US-Situs** · P/NAV **`{pm['weighted_p_nav']:.2f}×`** · Net After-WHT Yield **`{pm['weighted_net_yield_pct']:.2f}%`** · 3Y FFO Growth **`+{pm['weighted_ffo_growth_pct']:.2f}%`** · Gearing **`{pm['weighted_gearing_pct']:.1f}%`** · ICR **`{pm['weighted_icr']:.1f}×`** · Fixed Debt **`{pm['weighted_fixed_debt_pct']:.1f}%`**
- **3-Shock SAR Stress Test:** Rate Spike (`+100 bps`) **`{pm['stress_s1_rate_spike_sar_pct']:.1f}%`** · Global Recession (`HY +250 bps`) **`{pm['stress_s2_recession_sar_pct']:.1f}%`** · HK/AI Capex Bust **`{pm['stress_s3_hk_ai_bust_sar_pct']:.1f}%`**
"""


def build_dashboard_html(scored_data: dict, charter: dict) -> str:
    payload = json.dumps({"scored": scored_data, "charter": charter})
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>REITValue — Global 36-REIT Screener &amp; Consensus Charter</title>
<style>
  :root {{ --bg:#0b1020; --card:#121931; --border:#26335c; --text:#e6ecff; --muted:#98a6cc; --accent:#4cc9f0; --green:#2ee59d; --amber:#ffb703; --red:#ff5d73; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; background:var(--bg); color:var(--text); padding:22px; line-height:1.45; }}
  .wrap {{ max-width:1300px; margin:0 auto; }}
  h1 {{ margin:0 0 4px; font-size:24px; }}
  h2 {{ margin:0 0 12px; font-size:15px; color:var(--accent); text-transform:uppercase; letter-spacing:0.6px; }}
  .sub {{ color:var(--muted); font-size:13px; margin-bottom:16px; }}
  .grid {{ display:grid; gap:14px; margin-bottom:16px; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); }}
  .card {{ background:var(--card); border:1px solid var(--border); border-radius:12px; padding:16px; margin-bottom:16px; }}
  .kpi {{ font-size:24px; font-weight:800; margin:4px 0; }}
  .lbl {{ font-size:11px; color:var(--muted); text-transform:uppercase; }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th, td {{ padding:8px 10px; text-align:left; border-bottom:1px solid var(--border); }}
  th {{ color:var(--muted); font-size:11px; text-transform:uppercase; }}
  td.num, th.num {{ text-align:right; font-variant-numeric:tabular-nums; }}
  .mono {{ font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:12px; }}
  .badge {{ display:inline-block; padding:2px 8px; border-radius:999px; font-size:11px; font-weight:700; }}
  .b-pass {{ background:rgba(46,229,157,0.15); color:var(--green); }}
  .b-warn {{ background:rgba(255,183,3,0.15); color:var(--amber); }}
  select {{ background:var(--bg); color:var(--text); border:1px solid var(--border); padding:6px 10px; border-radius:6px; margin-bottom:12px; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>REITValue — Global 36-REIT Screener &amp; 5-Market Consensus Charter</h1>
  <div class="sub">Unbiased 9-Market Saudi After-WHT Evaluation (US, SG, HK, UK, EU, JP, AU, CA, SA) · Pure 100%-REIT Picker for MacroValue</div>
  <div class="grid" id="kpis"></div>
  <div class="card">
    <h2>Final 6-REIT Consensus Charter (0% US-Situs · 0% SG · 0% US · 0% Saudi)</h2>
    <table id="charterTable"></table>
  </div>
  <div class="card">
    <h2>Full 36-REIT Global Screener</h2>
    <select id="countryFilter"><option value="ALL">All 9 Markets (36 REITs)</option></select>
    <table id="screenerTable"></table>
  </div>
</div>
<script>
const {{ scored, charter }} = {payload};
const pm = charter.portfolio_metrics;
document.getElementById('kpis').innerHTML = [
  ['Weighted P/NAV', pm.weighted_p_nav.toFixed(2) + 'x', '20% Discount to NAV'],
  ['After-WHT Net Yield', pm.weighted_net_yield_pct.toFixed(2) + '%', 'Plus +' + pm.weighted_ffo_growth_pct.toFixed(1) + '% FFO Growth'],
  ['Gearing / ICR', pm.weighted_gearing_pct.toFixed(1) + '% / ' + pm.weighted_icr.toFixed(1) + 'x', pm.weighted_fixed_debt_pct.toFixed(0) + '% Fixed Debt'],
  ['US-Situs Exposure', pm.us_situs_pct.toFixed(0) + '%', 'Zero US Estate Tax'],
].map(([l,v,s]) => `<div class="card" style="margin:0"><div class="lbl">${{l}}</div><div class="kpi">${{v}}</div><span class="badge b-pass">${{s}}</span></div>`).join('');

document.getElementById('charterTable').innerHTML =
  '<thead><tr><th>Wt</th><th>Ticker</th><th>Name</th><th>Mkt (WHT)</th><th>Votes</th><th>Bear Rating</th><th class="num">Net Yld</th><th class="num">FFOg</th><th class="num">P/NAV</th><th class="num">Est. TR</th></tr></thead><tbody>' +
  charter.positions.map(p => `<tr><td><b>${{p.target_pct.toFixed(0)}}%</b></td><td class="mono"><b>${{p.ticker}}</b></td><td>${{p.name}}</td><td>${{p.country}} (${{p.wht}}%)</td><td>${{p.votes}}</td><td><span class="badge b-warn">${{p.bear_rating}}</span></td><td class="num">${{p.net_yield_pct.toFixed(2)}}%</td><td class="num">+${{p.ffo_growth_3y_pct.toFixed(1)}}%</td><td class="num">${{p.p_nav.toFixed(2)}}x</td><td class="num"><b>${{p.est_after_tax_tr_pct.toFixed(1)}}%</b></td></tr>`).join('') + '</tbody>';

const sel = document.getElementById('countryFilter');
[...new Set(scored.ranked_reits.map(r => r.country))].sort().forEach(c => {{
  const o = document.createElement('option'); o.value = c; o.textContent = c; sel.appendChild(o);
}});

function renderScreener(filter) {{
  const list = filter === 'ALL' ? scored.ranked_reits : scored.ranked_reits.filter(r => r.country === filter);
  document.getElementById('screenerTable').innerHTML =
    '<thead><tr><th>#</th><th>Ticker</th><th>Name</th><th>Mkt</th><th>Sector</th><th class="num">WHT</th><th class="num">Net Yld</th><th class="num">FFOg</th><th class="num">P/NAV</th><th class="num">Gear</th><th class="num">ICR</th><th class="num">Score</th></tr></thead><tbody>' +
    list.map(r => `<tr><td>${{r.rank}}</td><td class="mono"><b>${{r.ticker}}</b></td><td>${{r.name}}</td><td>${{r.country}}</td><td>${{r.sector}}</td><td class="num">${{r.wht_pct.toFixed(1)}}%</td><td class="num">${{r.net_yield_pct.toFixed(2)}}%</td><td class="num">+${{r.ffo_growth_3y_pct.toFixed(1)}}%</td><td class="num">${{r.p_nav.toFixed(2)}}x</td><td class="num">${{r.gearing_pct.toFixed(1)}}%</td><td class="num">${{r.icr.toFixed(1)}}x</td><td class="num"><b>${{r.composite_score.toFixed(1)}}</b></td></tr>`).join('') + '</tbody>';
}}
sel.addEventListener('change', () => renderScreener(sel.value));
renderScreener('ALL');
</script>
</body>
</html>
"""


def run_build() -> dict:
    from importlib.util import module_from_spec, spec_from_file_location

    spec = spec_from_file_location("s1", ROOT / "pipeline" / "01_score_universe.py")
    s1 = module_from_spec(spec)
    spec.loader.exec_module(s1)
    scored = s1.run_scoring()
    charter = build_charter(scored)

    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    c_path = OUTPUTS_DIR / "charter.json"
    s_path = OUTPUTS_DIR / "reit_screener_report.md"
    d_path = OUTPUTS_DIR / "reit_debate_report.md"
    h_path = OUTPUTS_DIR / "reit_dashboard.html"

    c_path.write_text(json.dumps(charter, indent=2), encoding="utf-8")
    s_path.write_text(build_screener_markdown(scored, charter), encoding="utf-8")
    d_path.write_text(build_debate_markdown(charter), encoding="utf-8")
    h_path.write_text(build_dashboard_html(scored, charter), encoding="utf-8")
    return {"charter": str(c_path), "screener": str(s_path), "debate": str(d_path), "dashboard": str(h_path)}


if __name__ == "__main__":
    print(json.dumps(run_build(), indent=2))
