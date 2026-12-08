#!/usr/bin/env python3
"""
Standalone verification & summary demo for the Manchester United 2025/26–2026/27 Regime & Collapse Study.
Reads only exported CSVs and outputs/manutd_2026_verified.json with zero external raw-data dependencies.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VERIFIED_JSON = ROOT / "outputs" / "manutd_2026_verified.json"
OUT_DIR = ROOT / "outputs"


def main() -> None:
    d = json.loads(VERIFIED_JSON.read_text(encoding="utf-8"))
    csvs = sorted(OUT_DIR.glob("*.csv"))
    figs = sorted(OUT_DIR.glob("fig*.png"))
    st = d["epl_gw14_standing"]

    print("=" * 84)
    print("MANCHESTER UNITED 2025/26–2026/27 REGIME ANALYSIS — STANDALONE VERIFICATION SUMMARY")
    print("=" * 84)
    print(f"As of: {d['as_of']} | Table: #{st['Pos']} ({st['W']}W-{st['D']}D-{st['L']}L, {st['Pts']} pts, GD {st['GD']:+d})")
    print(f"Attack xG: {st['xG']:.2f} (#{st['xG_rk']}) | Finishing G-xG: {st['G_minus_xG']:+.2f} (#{st['Fin_rk']}) | Defense xGA: {st['xGA']:.2f} (#{st['xGA_rk']})")
    print(f"Exported CSVs: {len(csvs)} | Verified Charts: {len(figs)} | xG Cross-Val r={d['xg_cross_validation']['opp_xg_r']}")
    print()

    print("[1] 10,000x POISSON MONTE CARLO REALITY AUDIT")
    for r in d["monte_carlo_historical_10000x"]:
        print(
            f"  {r['block']:<27} Act={r['actual_pts']:>2} pts | xPts={r['xPts_mean']:>5.2f} "
            f"(90% CI [{r['xPts_p05']:>4.0f},{r['xPts_p95']:>4.0f}]) | Diff={r['pts_minus_xPts']:+6.2f} "
            f"| P(<=Act)={r['p_as_extreme_low']:>5.2f}% | P(>=Act)={r['p_as_extreme_high']:>5.2f}%"
        )
    print()

    print("[2] REMAINING 24-MATCH FULL 20-TEAM EPL SIMULATION (240 FIXTURES, 10,000x)")
    for r in d["monte_carlo_remaining_24g_scenarios_10000x"]:
        print(
            f"  {r['scenario']:<27} FinalPts={r['final_pts_mean']:>4.1f} (Med #{r['median_rank']:>2}) "
            f"| Releg={r['p_relegated_18_20']:>5.2f}% | Top10={r['p_top10_1_10']:>5.2f}% | Eur(1-7)={r['p_europe_1_7']:>5.2f}%"
        )
    print()

    print("[3] STARTING LEFT-BACK & DOUBLE-PIVOT STRUCTURAL AUDIT (26/27 EPL 14G)")
    for r in d["starting_lb_audit"]:
        print(f"  LB  {r['lb']:<18} ({r['games']}G): PPG {r['ppg']:.2f} | xG {r['xg']:.2f} | xGA {r['xga']:.2f} | xGD {r['xgd']:+.2f}")
    for r in d["starting_pivot_audit"]:
        print(f"  PIV {r['pivot']:<18} ({r['games']}G): PPG {r['ppg']:.2f} | xG {r['xg']:.2f} | xGA {r['xga']:.2f} | xGD {r['xgd']:+.2f}")
    print()

    print("[4] SCORELINE-CONTROLLED SUBSTITUTION IMPACT (52G, 146 NON-INJURY SUBS, 10,000x BOOTSTRAP)")
    for r in d["gamestate_sub_bootstrap_10000x"]:
        if r["state_grp"] != "ALL":
            print(
                f"  {r['era']:<16} | {r['state_grp']:<15} (n={r['n_subs']:>2}, avg {r['avg_min']:>4.1f}'): "
                f"dNet={r['delta_net_sh']:+5.2f} (95% CI [{r['ci_lo']}, {r['ci_hi']}], p={r['p_boot']})"
            )
    print("=" * 84)


if __name__ == "__main__":
    main()
