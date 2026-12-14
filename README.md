# REITValue — Global REIT Quantitative Screener & Expert-Swarm Pipeline

An unbiased, global **36-REIT** quantitative screener and **Real Estate Expert-Swarm** pipeline covering **9 major global markets** (US, Singapore, Hong Kong, UK, Europe, Japan, Australia, Canada, and Saudi Arabia) for a **Saudi Arabia resident (`0%` local tax)** investor.

Acts as a **pure `100%`-REIT stock picker** plugging directly into [`artmenga/macrovalue-allocation-pipeline`](https://github.com/artmenga/macrovalue-allocation-pipeline) (where Cash and Bonds are managed centrally).

## Expert Swarm Roster
- **Sam Zell** (`claude-opus-5-5-high`) — Deep-value replacement cost & P/NAV discounts
- **Jon Gray & Bruce Flatt** (`gemini-4-neon-high`) — Secular AI Data Centers & Logistics compounding at 0% Saudi CGT
- **Howard Marks** (`gemini-4-carbon-high`) — Triple Credit Gate (`Gear < 35%`, `ICR > 4.5×`, `Fixed ≥ 85%`) & after-WHT total return
- **Forensic Real Estate & Tax Bear** (`claude-opus-5-5-high`) — Primary-filing red-team (Magna single-tenant cap, UK SDRT/cluster cap, Spain ABB dilution, AU triple-stapled EOI WHT, 3-Shock SAR stress test)

## Final 100%-REIT Consensus Charter (0% US-Situs · 0% SG · 0% US · 0% Saudi)

| Weight | Ticker | Name | Market (WHT) | Votes | Bear Rating | Net Yield | 3Y FFOg | P/NAV |
|---:|---|---|---|---|---|---:|---:|---:|
| **22%** | `0823.HK` | Link REIT | HK (0%) | 3/3 | MODERATE | 7.15% | +2.4% | 0.56× |
| **22%** | `MRL.MC` | Merlin Properties SOCIMI | Spain (19%) | 3/3 | MODERATE | 3.60% | +7.6% | 0.72× |
| **20%** | `BBOX.L` | Tritax Big Box REIT | UK (20%) | 3/3 | MODERATE | 4.20% | +5.8% | 0.77× |
| **15%** | `GRT-UN.TO` | Granite REIT | Canada (25%) | 3/3 | MOD-HIGH | 3.64% | +5.5% | 0.82× |
| **13%** | `SGRO.L` | Segro PLC | UK (20%) | 2/3 | LOW-MOD | 3.16% | +7.2% | 0.81× |
| **8%** | `GMG.AX` | Goodman Group | Australia (15%) | 2/3 | HIGH (≤8%) | 0.81% | +13.5% | 1.65× |

## Quick Start

```bash
python3 pipeline/run_pipeline.py
python3 -m compileall -q pipeline tests
python3 -m unittest discover -s tests -v
```
