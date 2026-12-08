import json, os, glob, re
import numpy as np
import pandas as pd

np.random.seed(20261208)

from pathlib import Path
REPO_ROOT = Path(__file__).resolve().parent.parent
BASE = str(REPO_ROOT / "data_raw")
DATA = BASE
RAW = os.path.join(DATA, "raw_espn_all")
OUT = str(REPO_ROOT / "outputs")

df_m = pd.read_csv(os.path.join(OUT, "manutd_57_matches_master.csv"))
fpl_hist = pd.read_parquet(os.path.join(DATA, "fpl_2627_manutd_match_history.parquet"))
fpl_fix = pd.read_parquet(os.path.join(DATA, "fpl_2627_fixtures.parquet"))
fpl_all = pd.read_parquet(os.path.join(DATA, "fpl_2627_all_players.parquet"))
tbl = pd.read_csv(os.path.join(OUT, "epl_2627_standings_gw14.csv"))

# =====================================================================
# MODEL 1A: 10,000-RUN POISSON MONTE CARLO REALITY AUDIT (HISTORICAL)
# =====================================================================
N_SIM = 10000
epl = df_m[df_m["comp"].isin(["EPL_2526", "EPL_2627"])].copy()

def sim_block(sub_df, label):
    xgs = sub_df["mu_xg"].values
    xgas = sub_df["op_xg"].values
    act_pts = int(sub_df["pts"].sum())
    act_gd = int(sub_df["gd"].sum())
    # Shape: (N_SIM, n_matches)
    g_mu = np.random.poisson(xgs, size=(N_SIM, len(xgs)))
    g_op = np.random.poisson(xgas, size=(N_SIM, len(xgas)))
    pts = np.where(g_mu > g_op, 3, np.where(g_mu == g_op, 1, 0)).sum(axis=1)
    gds = (g_mu - g_op).sum(axis=1)
    # Two-sided / tail percentile
    pct_le = (pts <= act_pts).mean() * 100
    pct_ge = (pts >= act_pts).mean() * 100
    return {
        "block": label, "n_games": len(xgs),
        "actual_pts": act_pts, "xPts_mean": round(pts.mean(), 2),
        "xPts_sd": round(pts.std(), 2),
        "xPts_p05": round(np.percentile(pts, 5), 1),
        "xPts_p50": round(np.percentile(pts, 50), 1),
        "xPts_p95": round(np.percentile(pts, 95), 1),
        "pts_minus_xPts": round(act_pts - pts.mean(), 2),
        "pct_rank": round(pct_le, 2), # % of sims <= actual
        "p_as_extreme_high": round(pct_ge, 2),
        "p_as_extreme_low": round(pct_le, 2),
        "actual_gd": act_gd, "xGD_mean": round(gds.mean(), 2),
        "sim_pts_arr": pts,
    }

blocks = [
    ("Amorim_2526 (20G)", epl[epl["era"]=="Amorim_2526"]),
    ("Carrick_2526 (17G)", epl[epl["era"]=="Carrick_2526"]),
    ("Carrick_2627 (10G)", epl[epl["era"]=="Carrick_2627"]),
    ("Pochettino_2627_All (4G)", epl[epl["era"]=="Pochettino_2627"]),
    ("Pochettino_2627_11v11 (3G)", epl[(epl["era"]=="Pochettino_2627") & (epl["opp"]!="Liverpool")]),
    ("ManUtd_2627_All (14G)", epl[epl["comp"]=="EPL_2627"]),
]

mc_rows = []
mc_dist = {}
print("=== MODEL 1A: 10,000x POISSON MONTE CARLO REALITY AUDIT ===")
for lbl, sub in blocks:
    res = sim_block(sub, lbl)
    mc_dist[lbl] = res.pop("sim_pts_arr")
    mc_rows.append(res)
    print(f"  {lbl:28s}: Actual={res['actual_pts']:2d} pts | xPts={res['xPts_mean']:5.2f} (90% CI [{res['xPts_p05']:.0f}, {res['xPts_p95']:.0f}]) | Diff={res['pts_minus_xPts']:+6.2f} | P(<=Act)={res['p_as_extreme_low']:5.2f}% | P(>=Act)={res['p_as_extreme_high']:5.2f}%")

df_mc_hist = pd.DataFrame(mc_rows)
df_mc_hist.to_csv(os.path.join(OUT, "mc_historical_audit.csv"), index=False)
# Save sampled distributions for Fig 7
np.savez_compressed(os.path.join(OUT, "mc_hist_dists.npz"),
                    carrick25=mc_dist["Carrick_2526 (17G)"],
                    mu26=mc_dist["ManUtd_2627_All (14G)"],
                    carrick26=mc_dist["Carrick_2627 (10G)"],
                    poch11=mc_dist["Pochettino_2627_11v11 (3G)"])

# =====================================================================
# MODEL 1B: 10,000-RUN REMAINING 24-MATCH FULL EPL TABLE SIMULATION
# =====================================================================
# Estimate each of 20 teams' attack & defense rates from GW1-14 Opta xG/xGA with empirical Bayes shrinkage (prior weight = 6 games toward league avg)
lg_avg_xg = tbl["xG"].sum() / (tbl["GP"].sum()) # ~1.50 per team-game
W_PRIOR = 6.0
team_strength = {}
for _, r in tbl.iterrows():
    tid = int(r["team_id"])
    gp = float(r["GP"])
    att = (r["xG"] + W_PRIOR * lg_avg_xg) / (gp + W_PRIOR) / lg_avg_xg
    defn = (r["xGA"] + W_PRIOR * lg_avg_xg) / (gp + W_PRIOR) / lg_avg_xg
    team_strength[tid] = {
        "team": r["team"], "pts0": int(r["Pts"]), "gd0": int(r["GD"]), "gf0": int(r["GF"]),
        "att": att, "defn": defn
    }

# Home advantage multiplier from finished 26/27 EPL matches
done = fpl_fix[fpl_fix["finished"]==True]
h_avg = done["team_h_score"].mean()
a_avg = done["team_a_score"].mean()
home_mult = np.sqrt(h_avg / a_avg)
away_mult = 1.0 / home_mult
rem = fpl_fix[fpl_fix["finished"]==False].copy()
print(f"\n=== MODEL 1B: FULL 20-TEAM REMAINING SEASON SIMULATION ({len(rem)} fixtures, HomeMult={home_mult:.3f}) ===")

mu_tid = int(tbl[tbl["team"].str.contains("Man Utd", case=False)]["team_id"].iloc[0])

def sim_season_scenario(sc_name, mu_att_override=None, mu_def_override=None):
    tids = sorted(team_strength.keys())
    tid_to_i = {t: i for i, t in enumerate(tids)}
    n_t = len(tids)
    
    pts = np.zeros((N_SIM, n_t), dtype=np.int32)
    gds = np.zeros((N_SIM, n_t), dtype=np.int32)
    for t, info in team_strength.items():
        pts[:, tid_to_i[t]] = info["pts0"]
        gds[:, tid_to_i[t]] = info["gd0"]
    
    att_arr = np.array([team_strength[t]["att"] for t in tids])
    def_arr = np.array([team_strength[t]["defn"] for t in tids])
    mu_i = tid_to_i[mu_tid]
    if mu_att_override is not None: att_arr[mu_i] = mu_att_override
    if mu_def_override is not None: def_arr[mu_i] = mu_def_override
    
    for _, fx in rem.iterrows():
        hi = tid_to_i[int(fx["team_h"])]
        ai = tid_to_i[int(fx["team_a"])]
        lam_h = lg_avg_xg * att_arr[hi] * def_arr[ai] * home_mult
        lam_a = lg_avg_xg * att_arr[ai] * def_arr[hi] * away_mult
        gh = np.random.poisson(lam_h, size=N_SIM)
        ga = np.random.poisson(lam_a, size=N_SIM)
        pts[:, hi] += np.where(gh > ga, 3, np.where(gh == ga, 1, 0))
        pts[:, ai] += np.where(ga > gh, 3, np.where(ga == gh, 1, 0))
        gds[:, hi] += (gh - ga)
        gds[:, ai] += (ga - gh)
    
    # Rank each sim by (pts, gd, small tie-breaker)
    score_key = pts * 10000 + gds * 10 + np.random.uniform(0, 1, size=pts.shape)
    order = np.argsort(-score_key, axis=1)
    ranks = np.empty_like(order)
    rows_idx = np.arange(N_SIM)[:, None]
    ranks[rows_idx, order] = np.arange(1, n_t + 1)
    
    mu_rk = ranks[:, mu_i]
    mu_pts = pts[:, mu_i]
    res = {
        "scenario": sc_name,
        "mu_att_xg": round(att_arr[mu_i] * lg_avg_xg, 2),
        "mu_def_xga": round(def_arr[mu_i] * lg_avg_xg, 2),
        "final_pts_mean": round(mu_pts.mean(), 1),
        "final_pts_p10": round(np.percentile(mu_pts, 10), 1),
        "final_pts_p50": round(np.percentile(mu_pts, 50), 1),
        "final_pts_p90": round(np.percentile(mu_pts, 90), 1),
        "median_rank": int(np.median(mu_rk)),
        "p_relegated_18_20": round((mu_rk >= 18).mean() * 100, 2),
        "p_bottom_half_11_17": round(((mu_rk >= 11) & (mu_rk <= 17)).mean() * 100, 2),
        "p_top10_1_10": round((mu_rk <= 10).mean() * 100, 2),
        "p_europe_1_7": round((mu_rk <= 7).mean() * 100, 2),
        "pts_arr": mu_pts, "rk_arr": mu_rk
    }
    print(f"  {sc_name:34s}: FinalPts={res['final_pts_mean']:.1f} (80%CI [{res['final_pts_p10']:.0f},{res['final_pts_p90']:.0f}]) | MedRk={res['median_rank']:2d} | Releg={res['p_relegated_18_20']:5.2f}% | Top10={res['p_top10_1_10']:5.2f}% | Eur(1-7)={res['p_europe_1_7']:5.2f}%")
    return res

# Scenario A: Status Quo (GW1-14 Empirical Bayes Opta rate: ~1.70 xG / 1.85 xGA)
# Scenario B: Pochettino 11v11 Trajectory (shrunk modestly toward mean: 1.90 xG / 1.75 xGA)
# Scenario C: Pochettino + Jan LB/DM Upgrade + Spine Return (1.95 xG / 1.45 xGA)
# Scenario D: Worst-Case Injury Cascade / No Defensive Fix (1.60 xG / 2.05 xGA)
sc_list = [
    sim_season_scenario("A_StatusQuo_GW1_14_Rate", None, None),
    sim_season_scenario("B_Poch_11v11_Stabilized", 1.90/lg_avg_xg, 1.72/lg_avg_xg),
    sim_season_scenario("C_Poch_Plus_Jan_LB_DM_Fix", 1.95/lg_avg_xg, 1.42/lg_avg_xg),
    sim_season_scenario("D_Injury_Cascade_NoFix", 1.55/lg_avg_xg, 2.05/lg_avg_xg),
]
np.savez_compressed(os.path.join(OUT, "mc_season_proj.npz"),
                    pts_A=sc_list[0]["pts_arr"], rk_A=sc_list[0]["rk_arr"],
                    pts_B=sc_list[1]["pts_arr"], rk_B=sc_list[1]["rk_arr"],
                    pts_C=sc_list[2]["pts_arr"], rk_C=sc_list[2]["rk_arr"],
                    pts_D=sc_list[3]["pts_arr"], rk_D=sc_list[3]["rk_arr"])
df_sc = pd.DataFrame([{k:v for k,v in d.items() if not k.endswith("_arr")} for d in sc_list])
df_sc.to_csv(os.path.join(OUT, "mc_season_scenarios.csv"), index=False)

# =====================================================================
# MODEL 2: PLAYER & LINEUP ON/OFF xGA/90 FORENSIC ANALYSIS (11v11 OPTA)
# =====================================================================
# Filter valid MU GW1-14 fixtures
valid_fix = fpl_hist[fpl_hist["minutes"]>0].groupby(["round","kickoff_time","opp_name"]).size().reset_index(name="n_pl")
valid_fix = valid_fix[valid_fix["n_pl"]>=11]
fc = fpl_hist.merge(valid_fix[["round","kickoff_time","opp_name"]], on=["round","kickoff_time","opp_name"], how="inner")
fc["xgc_f"] = fc["expected_goals_conceded"].astype(float)
fc["xg_f"] = fc["expected_goals"].astype(float)

# Match-level totals for 13 11v11 matches (excl. GW11 Liverpool 8' red card AND also check all 14!)
m_tot = fc.groupby("round").agg(m_xgc=("xgc_f","max"), m_gc=("goals_conceded","max"), m_xg=("xg_f","sum")).reset_index()
# Also exclude GW9 Chelsea? No, keep 13 non-early-red EPL games (excl. GW11 Anfield 8' red which lasted 82 mins)
fc13 = fc[fc["round"] != 11].copy()
tot13_min = 13 * 90
tot13_xgc = m_tot[m_tot["round"] != 11]["m_xgc"].sum()
tot13_gc = m_tot[m_tot["round"] != 11]["m_gc"].sum()

print(f"\n=== MODEL 2A: INDIVIDUAL PLAYER ON/OFF xGA/90 (26/27 EPL 13G excl. Anfield 8' Red, Baseline={tot13_xgc/13:.2f}/90) ===")
onoff_rows = []
for pl in ["Shaw", "De Ligt", "Martinez", "Maguire", "Dalot", "Yoro", "Heaven", "Mazraoui", "Mainoo", "Tielemans", "Andrey Santos", "Baleba", "Mount", "Dorgu"]:
    sub = fc13[(fc13["web_name"]==pl) & (fc13["minutes"]>0)]
    on_min = int(sub["minutes"].sum())
    if on_min < 180: continue
    on_xgc = sub["xgc_f"].sum()
    on_gc = int(sub["goals_conceded"].sum())
    off_min = tot13_min - on_min
    off_xgc = tot13_xgc - on_xgc
    off_gc = tot13_gc - on_gc
    on_rate = on_xgc / on_min * 90
    off_rate = off_xgc / off_min * 90
    diff = on_rate - off_rate
    onoff_rows.append({
        "player": pl, "on_min": on_min, "off_min": off_min,
        "on_xga90": round(on_rate, 2), "off_xga90": round(off_rate, 2),
        "delta_xga90": round(diff, 2),
        "on_ga90": round(on_gc/on_min*90, 2), "off_ga90": round(off_gc/off_min*90, 2),
    })
df_onoff = pd.DataFrame(onoff_rows).sort_values("delta_xga90", ascending=False)
print(df_onoff.to_string(index=False))
df_onoff.to_csv(os.path.join(OUT, "onoff_xga90_11v11.csv"), index=False)

# MODEL 2B: Exact Starting LB Identity & Starting Pivot Pairing (from raw ESPN rosters x Opta match xG/xGA)
raw_map = {}
for fp in glob.glob(os.path.join(RAW, "EPL_2627_*.json")):
    eid = os.path.basename(fp).rsplit("_", 1)[-1].replace(".json", "")
    raw_map[eid] = fp

epl26 = df_m[df_m["comp"]=="EPL_2627"].sort_values("round").copy()
lineup_rows = []
for _, r in epl26.iterrows():
    eid = str(r["event_id"])
    with open(raw_map[eid]) as f:
        d = json.load(f)
    lb_name, rb_name, cbs, pivs = "", "", [], []
    for ro in d.get("rosters", []):
        if "Manchester United" in ro.get("team",{}).get("displayName",""):
            for p in ro.get("roster", []):
                if not p.get("starter"): continue
                nm = p.get("athlete",{}).get("displayName","")
                pos = p.get("position",{}).get("abbreviation","")
                if pos == "LB": lb_name = nm
                elif pos == "RB": rb_name = nm
                elif pos in ("CD-R","CD-L","CD"): cbs.append(nm.split()[-1])
                elif pos in ("LM","RM","DM","CM-L","CM-R"): pivs.append(nm.split()[-1])
    lineup_rows.append({
        "round": int(r["round"]), "opp": r["opp"], "era": r["era"],
        "lb": lb_name, "rb": rb_name, "cbs": "+".join(sorted(cbs)), "pivot": "+".join(sorted(pivs)),
        "mu_xg": r["mu_xg"], "op_xg": r["op_xg"], "xgd": r["xgd"], "mu_g": r["mu_g"], "op_g": r["op_g"], "pts": r["pts"]
    })
df_lu = pd.DataFrame(lineup_rows)
print("\n=== MODEL 2B: STARTING LEFT-BACK IDENTITY AUDIT (ALL 14 EPL GAMES) ===")
print(df_lu.groupby("lb").agg(G=("round","count"), PPG=("pts","mean"), xG=("mu_xg","mean"), xGA=("op_xg","mean"), xGD=("xgd","mean"), GA=("op_g","mean")).round(2).to_string())
print("\n=== MODEL 2C: STARTING DOUBLE-PIVOT PAIRING AUDIT (ALL 14 EPL GAMES) ===")
print(df_lu.groupby("pivot").agg(G=("round","count"), PPG=("pts","mean"), xG=("mu_xg","mean"), xGA=("op_xg","mean"), xGD=("xgd","mean"), GA=("op_g","mean")).round(2).to_string())
df_lu.to_csv(os.path.join(OUT, "lineup_combos_2627.csv"), index=False)

# =====================================================================
# MODEL 3: GAME-STATE-CONTROLLED SUBSTITUTION IMPACT (57 MATCHES, 176 SUBS)
# =====================================================================
def to_min(clk):
    if not clk: return None
    s = str(clk).replace("'","").strip()
    if "+" in s:
        a, b = s.split("+", 1)
        try: return int(a) + int(b)*0.01
        except: return None
    try: return float(s)
    except: return None

raw_all_map = {}
for fp in glob.glob(os.path.join(RAW, "*.json")):
    eid = os.path.basename(fp).rsplit("_", 1)[-1].replace(".json", "")
    raw_all_map[eid] = fp

gs_rows = []
for _, row in df_m[df_m["comp"].isin(["EPL_2526","EPL_2627"])].iterrows():
    eid = str(row["event_id"])
    fp = raw_all_map.get(eid)
    if not fp: continue
    with open(fp) as f:
        d = json.load(f)
    evs = []
    for c in d.get("commentary", []):
        m = to_min(c.get("time",{}).get("displayValue",""))
        txt = c.get("text","")
        if m is None or not txt: continue
        low = txt.lower()
        et = None
        if low.startswith("goal!") or low.startswith("own goal by "): et = "GOAL"
        elif low.startswith("attempt ") or "hits the " in low or "penalty saved" in low: et = "SHOT"
        elif low.startswith("substitution, manchester united"): et = "SUB"
        if not et: continue
        if et == "SUB":
            tm = "MU"
        elif et == "GOAL" and low.startswith("own goal by "):
            tm = "OPP" if "manchester united" in low.split(".")[0] else "MU"
        else:
            mp = re.search(r"\(([^)]+)\)", txt)
            tm = "MU" if (mp and "manchester united" in mp.group(1).lower()) else "OPP"
        box = any(k in low for k in ["centre of the box","left side of the box","right side of the box","very close range","six yard box","converts the penalty"])
        evs.append((m, et, tm, box, txt))
    
    # Group non-injury MU subs by minute
    sub_mins = sorted(set(int(e[0]) for e in evs if e[1]=="SUB" and "injury" not in e[4].lower()))
    for sm in sub_mins:
        # Score at minute sm (strictly before sm)
        mu_sc = sum(1 for e in evs if e[1]=="GOAL" and e[2]=="MU" and e[0] < sm)
        op_sc = sum(1 for e in evs if e[1]=="GOAL" and e[2]=="OPP" and e[0] < sm)
        state = "Trailing" if mu_sc < op_sc else ("Leading" if mu_sc > op_sc else "Tied")
        pre = [e for e in evs if (sm - 15) <= e[0] < sm and e[1] in ("SHOT","GOAL")]
        post = [e for e in evs if sm < e[0] <= (sm + 15) and e[1] in ("SHOT","GOAL")]
        pre_mu = sum(1 for e in pre if e[2]=="MU")
        pre_op = sum(1 for e in pre if e[2]=="OPP")
        post_mu = sum(1 for e in post if e[2]=="MU")
        post_op = sum(1 for e in post if e[2]=="OPP")
        pre_net = pre_mu - pre_op
        post_net = post_mu - post_op
        gs_rows.append({
            "era": row["era"], "date": row["date"], "opp": row["opp"], "sub_min": sm,
            "state": state, "score_diff": mu_sc - op_sc,
            "pre_mu": pre_mu, "post_mu": post_mu, "delta_mu": post_mu - pre_mu,
            "pre_op": pre_op, "post_op": post_op, "delta_op": post_op - pre_op,
            "pre_net": pre_net, "post_net": post_net, "delta_net": post_net - pre_net
        })

df_gs = pd.DataFrame(gs_rows)
df_gs.to_csv(os.path.join(OUT, "gamestate_subs_52epl.csv"), index=False)

print("\n=== MODEL 3: GAME-STATE-CONTROLLED SUBSTITUTION IMPACT (PAIRED BOOTSTRAP 10,000x) ===")
def boot_ci(arr):
    if len(arr) < 2: return (np.nan, np.nan, np.nan)
    bs = np.random.choice(arr, size=(10000, len(arr)), replace=True).mean(axis=1)
    p_pos = (bs <= 0).mean() * 2 # two-sided approx
    p_val = min(1.0, 2 * min((bs <= 0).mean(), (bs >= 0).mean()))
    return (round(np.percentile(bs, 2.5), 2), round(np.percentile(bs, 97.5), 2), round(p_val, 3))

gs_summary = []
for era in ["Amorim_2526", "Carrick_2526", "Carrick_2627", "Pochettino_2627"]:
    for st_grp, mask in [("ALL", df_gs["era"]==era), ("Trailing", (df_gs["era"]==era)&(df_gs["state"]=="Trailing")), ("Tied_or_Leading", (df_gs["era"]==era)&(df_gs["state"]!="Trailing"))]:
        sub = df_gs[mask]
        if len(sub) == 0: continue
        lo, hi, pv = boot_ci(sub["delta_net"].values)
        gs_summary.append({
            "era": era, "state_grp": st_grp, "n_subs": len(sub),
            "avg_min": round(sub["sub_min"].mean(), 1),
            "delta_mu_sh": round(sub["delta_mu"].mean(), 2),
            "delta_op_sh": round(sub["delta_op"].mean(), 2),
            "delta_net_sh": round(sub["delta_net"].mean(), 2),
            "ci_lo": lo, "ci_hi": hi, "p_boot": pv
        })
        print(f"  {era:16s} | {st_grp:15s} (n={len(sub):2d}, avg {sub['sub_min'].mean():4.1f}'): ΔMU={sub['delta_mu'].mean():+.2f}, ΔOPP={sub['delta_op'].mean():+.2f}, ΔNet={sub['delta_net'].mean():+.2f} (95% CI [{lo}, {hi}], p={pv})")
pd.DataFrame(gs_summary).to_csv(os.path.join(OUT, "gamestate_subs_summary.csv"), index=False)
