# 33.7% Relegation Risk (61.4% With Injuries): How Manchester United Became Real Relegation Candidates
### Carrick's Top-0.52% Bubble, the £155M Summer Window Hole, 12-Coach Culture Clash & 57-Match 90-Minute Breakdown

[한국어 README 보기](README.ko.md) · [KU-SDA Magazine Feature (Korean Markdown)](ku_sda_manutd_carrick_pochettino_2026.md) · [Print PDF (13p)](ku_sda_manutd_carrick_pochettino_2026.pdf) · [Series Part 2 (Dec 14 Pochettino Sack Verdict)](https://github.com/jameshui0228/epl-manutd-pochettino-verdict-2026)

---

## Executive Summary (As of December 8, 2026 — EPL GW14)

Sitting **19th in the Premier League (11 pts, 2W-5D-7L, -12 GD)** even after Mauricio Pochettino's first win against Coventry City (3–1), Manchester United's 2026/27 collapse is examined here through **qualitative coaching-philosophy comparisons across all 12 departed/incoming staff**, **90-minute match-by-match reconstruction across 57 matches** (`38` 25/26 EPL + `14` 26/27 EPL + `5` 26/27 UCL), **interval Opta `xGA` decomposition**, and **three statistical inference models** (10,000x Poisson Monte Carlo, On/Off `xGA/90` lineup analysis, and Scoreline-Controlled Substitution Bootstraps).

### Five Core Findings

1. **Carrick's 25/26 3rd-Place Surge (`39 pts`, `2.29 PPG`) Was a Top-`0.52%` (1-in-192) Monte Carlo Outlier**
   - Across 10,000 Poisson simulations of Carrick's 17 match-by-match `(xG, xGA)` pairs, expected points were **`26.20` (90% CI `[18, 34]`)** — actual points exceeded `xPts` by **`+12.80` (`+9.63` goals)**.
   - Conversely, United's current **11 points (19th)** sit in the **bottom `8.57%`** vs. **`17.63 xPts`** (5th-ranked attack `24.70 xG`, 18th finishing `-6.70 G−xG`, 19th defense `27.80 xGA`; **all 7 steepest YoY Opta `BPS/90` drops are defenders**).
2. **Remaining 24-Match Full-League Simulation: Relegation Risk Drops `33.7% → 3.0%` With a Jan LB/DM Fix**
   - Simulating all **240 remaining 2026/27 EPL fixtures** across all 20 clubs 10,000 times yields a **`33.69%` relegation probability** under status quo (`41.8` pts; **`61.36%`** if injuries worsen), **`13.13%`** under Pochettino stabilization, and **`3.04%`** (`51.5` pts, `47.8%` Top-10) if January LB/DM additions bring `xGA` down to `1.42/G`.
3. **On/Off `xGA/90` Proof of the Left-Back & Pivot Trap**
   - With **Luke Shaw** starting at natural LB (`7G`), Man Utd posts **`xGA 1.50 · xGD +0.46` (`On -0.66 xGA/90`)**. Improvising with **Diogo Dalot LB (`xGA 2.36`)** or **Lisandro Martínez LB (`xGA 3.39`)** collapses the backline. In midfield, only **`Andrey Santos + Youri Tielemans`** (`xGA 1.10 · xGD +0.93`) balanced defense and progression.
4. **Scoreline-Controlled Substitution Bootstrap (`52G`, `146` Non-Injury Subs, `10,000x`)**
   - Carrick 26/27's **trailing subs (`n=16`, avg `69.8'`)** actually generated a statistically significant net shot gain (**`ΔNet = +1.50`, `p = 0.013`**) — his fatal mistakes were **waiting too late** and **tied/leading defensive subs backfiring (`ΔNet = -0.92`)**, mirroring Amorim's tied/leading subs (`ΔNet = -0.86`, `p = 0.041`).
5. **12-Coach Cultural Shift & Defensive Rule Collision**
   - Transitioning from **Steve Holland / Craig Mawson** (mid-block offside line, Burnley line-stopping) to **Jesús Pérez / Miguel D'Agostino / Toni Jiménez** (Tactical Periodisation, Gacon Test, 2v2/4v4 pressing drills, Hugo Lloris sweeper-keeper model) triggered an immediate rule clash — confirmed by **Luke Shaw on Sky Sports (GW13 Newcastle)** — spiking fast-break/through-ball concessions from **`0%` to `36.4%`**.

---

## Quick Verification & Reproduction

```bash
python3 portfolio_demo.py
pip install -r requirements.txt
python3 scripts/reproduce_all_charts.py
```

## Key Visuals

![52-Match EPL Trajectory](outputs/fig1_regime_trajectory_57matches.png)
![10,000x Monte Carlo Bubble & Relegation Simulation](outputs/fig7_monte_carlo_relegation_and_bubble.png)
![Player/Lineup On/Off xGA & Substitution Bootstrap](outputs/fig8_onoff_xga_and_gamestate_subs.png)
![Time-Interval Opta xGA & Conceded-Goal Taxonomy](outputs/fig2_telescoping_xga_and_subs.png)

---

## Data Hygiene & Limitations

- **Verified Sources**: Official Premier League FPL Opta API (`476` player-match logs, `380` fixtures, `r = 0.9999` cross-validated vs. Football-Data.co.uk), ESPN Public Soccer API (`57` full match JSONs), `xgmind`, 2026 primary interviews, and Transfermarkt Nov 2026 values.
- **EULA Compliance**: Raw Football Manager database dumps and `.fm` saves are excluded via `.gitignore`.
- **Limitations**: Excludes tactical-cam video, 22-player optical tracking, `(x, y)` pass networks / PPDA (unavailable free post-FBref Opta termination), and paywalled articles.
