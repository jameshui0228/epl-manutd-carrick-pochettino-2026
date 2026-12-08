import json, os, re, glob
import numpy as np
import pandas as pd

from pathlib import Path
REPO_ROOT = Path(__file__).resolve().parent.parent
BASE = str(REPO_ROOT / "data_raw")
DATA = BASE
RAW = os.path.join(DATA, "raw_espn_all")
OUT = str(REPO_ROOT / "outputs")
os.makedirs(OUT, exist_ok=True)

espn_df = pd.read_parquet(os.path.join(DATA, "espn_manutd_57_matches.parquet"))
fpl_hist = pd.read_parquet(os.path.join(DATA, "fpl_2627_manutd_match_history.parquet"))
fpl_all = pd.read_parquet(os.path.join(DATA, "fpl_2627_all_players.parquet"))
fpl_past = pd.read_parquet(os.path.join(DATA, "fpl_manutd_past_seasons.parquet"))
fd = pd.read_parquet(os.path.join(DATA, "football_data_epl_2527.parquet"))
xgm = pd.read_parquet(os.path.join(DATA, "xgmind_manutd_matches.parquet"))

def to_min(clk):
    if not clk:
        return None
    s = str(clk).replace("'", "").strip()
    if "+" in s:
        a, b = s.split("+", 1)
        try:
            return int(a) + int(b) * 0.01
        except:
            return None
    try:
        return float(s)
    except:
        return None

def get_era(comp, dt):
    if comp == "EPL_2526":
        if dt <= "2026-01-05": return "Amorim_2526"
        if dt <= "2026-01-10": return "Fletcher_2526"
        return "Carrick_2526"
    else:
        if dt <= "2026-11-12": return "Carrick_2627"
        return "Pochettino_2627"

def classify_goal_text(txt):
    low = txt.lower()
    if "penalty" in low: return "Penalty"
    if "own goal" in low: return "OwnGoal"
    if "following a corner" in low: return "Corner"
    if "following a set piece" in low or "direct free kick" in low or "from a free kick" in low: return "SetPiece_FK"
    if "fast break" in low: return "FastBreak"
    if "with a through ball" in low: return "ThroughBall"
    if "with a cross" in low: return "OpenPlay_Cross"
    if "outside the box" in low: return "OutsideBox"
    return "OpenPlay_Box"

# Build map of event_id -> raw json path
raw_map = {}
for fp in glob.glob(os.path.join(RAW, "*.json")):
    eid = os.path.basename(fp).rsplit("_", 1)[-1].replace(".json", "")
    raw_map[eid] = fp

# Map FPL rounds cleanly (filter out players' pre-transfer matches by keeping only actual MU fixtures: those where >= 11 MU players played)
fpl_fix_counts = fpl_hist[fpl_hist["minutes"] > 0].groupby(["round", "kickoff_time", "opp_name"]).size().reset_index(name="n_pl")
valid_fpl_fix = fpl_fix_counts[fpl_fix_counts["n_pl"] >= 11].copy()
valid_fpl_fix["date"] = valid_fpl_fix["kickoff_time"].str.slice(0, 10)
fpl_date_to_rnd = dict(zip(valid_fpl_fix["date"], valid_fpl_fix["round"]))
# Keep clean fpl_hist restricted to valid MU fixtures
fpl_clean = fpl_hist.merge(valid_fpl_fix[["round", "kickoff_time", "opp_name"]], on=["round", "kickoff_time", "opp_name"], how="inner")

# Also load xgmind & football-data xG lookup by date
fd_mu = fd[(fd["HomeTeam"]=="Man United") | (fd["AwayTeam"]=="Man United")].copy()
fd_mu["date_iso"] = pd.to_datetime(fd_mu["Date"], dayfirst=True, errors="coerce").dt.strftime("%Y-%m-%d")
fd_xg = {}
for _, r in fd_mu.iterrows():
    if pd.notna(r.get("HxG")) and pd.notna(r.get("AxG")):
        if r["HomeTeam"] == "Man United":
            fd_xg[r["date_iso"]] = (float(r["HxG"]), float(r["AxG"]))
        else:
            fd_xg[r["date_iso"]] = (float(r["AxG"]), float(r["HxG"]))

xgm_xg = {}
for _, r in xgm.iterrows():
    dt = str(r.get("match_date", ""))[:10]
    if pd.notna(r.get("xg_home")) and pd.notna(r.get("xg_away")):
        is_h = "manchester united" in str(r.get("home_team", "")).lower() or "man united" in str(r.get("home_team", "")).lower()
        if is_h:
            xgm_xg[dt] = (float(r["xg_home"]), float(r["xg_away"]))
        else:
            xgm_xg[dt] = (float(r["xg_away"]), float(r["xg_home"]))

match_records = []
goal_records = []
sub_records = []
fpl_interval_records = []
detailed_2627_text = []

espn_df = espn_df.sort_values("date").reset_index(drop=True)

for idx, row in espn_df.iterrows():
    eid = str(row["event_id"])
    dt = str(row["date"])[:10]
    comp = row["comp_tag"]
    era = get_era(comp, dt)
    opp = row["opp_name"]
    ha = row["home_away"]
    mu_g = int(row["mu_goals"])
    op_g = int(row["opp_goals"])
    
    fp = raw_map.get(eid)
    if not fp:
        continue
    with open(fp) as f:
        d = json.load(f)
    
    # Boxscore stats
    mu_st, op_st = {}, {}
    for tm in d.get("boxscore", {}).get("teams", []):
        tname = tm.get("team", {}).get("displayName", "")
        st = {s.get("name"): s.get("displayValue") for s in tm.get("statistics", [])}
        if "Manchester United" in tname:
            mu_st = st
        else:
            op_st = st

    # Rosters
    mu_starters, mu_subs_in = [], []
    mu_form, op_form = "", ""
    for r in d.get("rosters", []):
        tname = r.get("team", {}).get("displayName", "")
        if "Manchester United" in tname:
            mu_form = r.get("formation", "")
            for p in r.get("roster", []):
                ath = p.get("athlete", {}).get("displayName", "")
                pos = p.get("position", {}).get("abbreviation", "?")
                slot = p.get("formationPlace", "")
                if p.get("starter"):
                    mu_starters.append((int(slot) if str(slot).isdigit() else 99, ath, pos))
                elif p.get("subbedIn"):
                    mu_subs_in.append(ath)
        else:
            op_form = r.get("formation", "")
    mu_starters.sort()

    # Parse commentary events
    events = []
    for c in d.get("commentary", []):
        clk = c.get("time", {}).get("displayValue", "")
        m = to_min(clk)
        txt = c.get("text", "")
        if m is None or not txt:
            continue
        low = txt.lower()
        etype = None
        if low.startswith("goal!") or low.startswith("own goal by "):
            etype = "GOAL"
        elif low.startswith("attempt ") or "hits the " in low or "penalty saved" in low:
            etype = "SHOT"
        elif low.startswith("substitution,"):
            etype = "SUB"
        elif low.startswith("corner,"):
            etype = "CORNER"
        elif "red card" in low or "second yellow card" in low:
            etype = "RED"
        elif "delay in match because of an injury" in low:
            etype = "INJ_DELAY"
        if not etype:
            continue
        team = "UNK"
        if etype == "SUB":
            team = "MU" if "substitution, manchester united" in low else "OPP"
        elif etype == "CORNER":
            team = "MU" if "corner, manchester united" in low else "OPP"
        elif etype == "GOAL":
            if low.startswith("own goal by "):
                # If MU player scores OG, goal is for OPP!
                m_par = re.search(r"\(([^)]+)\)", txt)
                scorer_team = "MU" if (m_par and "manchester united" in m_par.group(1).lower()) else "OPP"
                team = "OPP" if scorer_team == "MU" else "MU"
            else:
                m_par = re.search(r"\(([^)]+)\)", txt)
                team = "MU" if (m_par and "manchester united" in m_par.group(1).lower()) else "OPP"
        elif etype == "SHOT":
            m_par = re.search(r"\(([^)]+)\)", txt)
            team = "MU" if (m_par and "manchester united" in m_par.group(1).lower()) else "OPP"
        else:
            team = "MU" if "manchester united" in low else "OPP"
        box = any(k in low for k in ["centre of the box", "left side of the box", "right side of the box", "very close range", "six yard box", "converts the penalty"])
        outside = "outside the box" in low
        cross_ast = "with a cross" in low
        thru_ast = "with a through ball" in low
        fastbrk = "fast break" in low
        events.append({
            "min": m, "clk": clk, "type": etype, "team": team,
            "box": box, "outside": outside, "cross_ast": cross_ast,
            "thru_ast": thru_ast, "fastbrk": fastbrk, "txt": txt
        })

    # Record goals
    for e in events:
        if e["type"] == "GOAL":
            gtype = classify_goal_text(e["txt"])
            goal_records.append({
                "comp": comp, "era": era, "date": dt, "event_id": eid,
                "opp": opp, "ha": ha, "scoring_team": e["team"],
                "min": e["min"], "clk": e["clk"], "goal_type": gtype,
                "txt": e["txt"]
            })

    # Sub before/after 15 min windows for MU
    mu_sub_groups = {}
    for e in events:
        if e["type"] == "SUB" and e["team"] == "MU":
            sm = int(e["min"])
            mu_sub_groups.setdefault(sm, []).append(e["txt"].replace("Substitution, Manchester United. ", ""))
    
    sub_summary_strs = []
    for sm in sorted(mu_sub_groups.keys()):
        pre = [e for e in events if (sm - 15) <= e["min"] < sm and e["type"] in ("SHOT","GOAL")]
        post = [e for e in events if sm < e["min"] <= (sm + 15) and e["type"] in ("SHOT","GOAL")]
        pre_mu = sum(1 for e in pre if e["team"]=="MU")
        pre_mu_bx = sum(1 for e in pre if e["team"]=="MU" and e["box"])
        pre_op = sum(1 for e in pre if e["team"]=="OPP")
        post_mu = sum(1 for e in post if e["team"]=="MU")
        post_mu_bx = sum(1 for e in post if e["team"]=="MU" and e["box"])
        post_op = sum(1 for e in post if e["team"]=="OPP")
        post_g_mu = sum(1 for e in post if e["type"]=="GOAL" and e["team"]=="MU")
        post_g_op = sum(1 for e in post if e["type"]=="GOAL" and e["team"]=="OPP")
        is_inj = any("injury" in s.lower() for s in mu_sub_groups[sm])
        sub_records.append({
            "comp": comp, "era": era, "date": dt, "opp": opp, "sub_min": sm,
            "is_injury_sub": is_inj, "subs": " | ".join(mu_sub_groups[sm]),
            "pre_mu_sh": pre_mu, "pre_mu_box": pre_mu_bx, "pre_op_sh": pre_op,
            "post_mu_sh": post_mu, "post_mu_box": post_mu_bx, "post_op_sh": post_op,
            "delta_mu_sh": post_mu - pre_mu, "delta_mu_box": post_mu_bx - pre_mu_bx,
            "delta_op_sh": post_op - pre_op, "post_g_mu": post_g_mu, "post_g_op": post_g_op
        })
        sub_summary_strs.append(f"@{sm}'({'INJ ' if is_inj else ''}{'; '.join(mu_sub_groups[sm])}): PRE {pre_mu}({pre_mu_bx}b)-{pre_op} -> POST {post_mu}({post_mu_bx}b)-{post_op} [G+{post_g_mu}/-{post_g_op}]")

    # xG lookup (Priority: Official FPL Opta for EPL_2627 -> Football-Data -> xgmind)
    rnd = fpl_date_to_rnd.get(dt) if comp == "EPL_2627" else None
    mu_xg, op_xg, xg_src = np.nan, np.nan, "none"
    fpl_match_df = pd.DataFrame()
    if rnd is not None:
        fpl_match_df = fpl_clean[(fpl_clean["round"] == rnd) & (fpl_clean["minutes"] > 0)].copy()
        if len(fpl_match_df) >= 11:
            mu_xg = float(fpl_match_df["expected_goals"].astype(float).sum())
            op_xg = float(fpl_match_df["expected_goals_conceded"].astype(float).max())
            xg_src = "FPL_Opta"
    if pd.isna(mu_xg) and dt in fd_xg:
        mu_xg, op_xg = fd_xg[dt]
        xg_src = "FootballData"
    if pd.isna(mu_xg) and dt in xgm_xg:
        mu_xg, op_xg = xgm_xg[dt]
        xg_src = "xgmind"

    # Telescoping Opta xGC intervals for EPL_2627!
    interval_str = ""
    if len(fpl_match_df) >= 11:
        # Collect boundary minutes from starter sub-outs (exact minutes played -> cumulative xGC from 0 to t)
        # and sub-ins (cumulative xGC from t to 90 -> 0..t = total - xGC_in)
        tot_xgc = float(fpl_match_df["expected_goals_conceded"].astype(float).max())
        pts = {0: 0.0, 90: tot_xgc}
        for _, pr in fpl_match_df.iterrows():
            m = int(pr["minutes"])
            xgc = float(pr["expected_goals_conceded"])
            if pr["starts"] == 1 and 1 <= m < 90:
                # starter exited at minute m (or m+1; round to nearest ESPN sub minute if close)
                pts[m] = xgc
            elif pr["starts"] == 0 and 1 <= m < 90:
                t_in = 90 - m
                if t_in not in pts:
                    pts[t_in] = max(0.0, round(tot_xgc - xgc, 2))
        # Merge adjacent points within 1 min (FPL uses 45/45, 66/23 etc.)
        sorted_t = sorted(pts.keys())
        clean_t = [sorted_t[0]]
        for t in sorted_t[1:]:
            if t - clean_t[-1] <= 2 and t != 90:
                continue
            clean_t.append(t)
        if clean_t[-1] != 90:
            clean_t.append(90)
        segs = []
        for a, b in zip(clean_t[:-1], clean_t[1:]):
            val = round(max(0.0, pts[b] - pts[a]), 2)
            segs.append(f"{a}-{b}':{val:.2f}")
            fpl_interval_records.append({"round": rnd, "date": dt, "opp": opp, "era": era, "t_start": a, "t_end": b, "xGA_seg": val, "xGA_per_15m": val / max(1, b-a) * 15})
        interval_str = " | ".join(segs)

    # Team shots/box/crosses/tackles
    mu_sh_ev = [e for e in events if e["type"] in ("SHOT","GOAL") and e["team"]=="MU"]
    op_sh_ev = [e for e in events if e["type"] in ("SHOT","GOAL") and e["team"]=="OPP"]
    mu_box_sh = sum(1 for e in mu_sh_ev if e["box"])
    op_box_sh = sum(1 for e in op_sh_ev if e["box"])
    mu_cross_ast = sum(1 for e in mu_sh_ev if e["cross_ast"])
    mu_thru_ast = sum(1 for e in mu_sh_ev if e["thru_ast"])
    mu_fb_sh = sum(1 for e in mu_sh_ev if e["fastbrk"])
    op_fb_sh = sum(1 for e in op_sh_ev if e["fastbrk"])
    mu_reds = [e["clk"] for e in events if e["type"]=="RED" and e["team"]=="MU"]
    op_reds = [e["clk"] for e in events if e["type"]=="RED" and e["team"]=="OPP"]
    
    def fnum(d_, k):
        try: return float(d_.get(k, np.nan))
        except: return np.nan

    mu_poss = fnum(mu_st, "possessionPct")
    mu_shots = fnum(mu_st, "totalShots")
    op_shots = fnum(op_st, "totalShots")
    mu_sot = fnum(mu_st, "shotsOnTarget")
    op_sot = fnum(op_st, "shotsOnTarget")
    mu_crosses = fnum(mu_st, "totalCrosses")
    mu_acc_crosses = fnum(mu_st, "accurateCrosses")
    mu_tackles = fnum(mu_st, "totalTackles")
    mu_eff_tackles = fnum(mu_st, "effectiveTackles")
    mu_saves = fnum(mu_st, "saves")
    op_saves = fnum(op_st, "saves")

    # 15-min shot counts
    b_sh_mu, b_sh_op = [], []
    for lo, hi in [(0,15),(15.01,30),(30.01,45.99),(46,60),(60.01,75),(75.01,99.99)]:
        b_sh_mu.append(sum(1 for e in mu_sh_ev if lo <= e["min"] <= hi))
        b_sh_op.append(sum(1 for e in op_sh_ev if lo <= e["min"] <= hi))

    match_records.append({
        "comp": comp, "era": era, "round": rnd, "date": dt, "event_id": eid,
        "ha": ha, "opp": opp, "mu_g": mu_g, "op_g": op_g, "gd": mu_g - op_g,
        "pts": 3 if mu_g > op_g else (1 if mu_g == op_g else 0),
        "mu_xg": mu_xg, "op_xg": op_xg, "xgd": (mu_xg - op_xg) if pd.notna(mu_xg) else np.nan,
        "xg_src": xg_src, "mu_form": mu_form, "op_form": op_form,
        "mu_poss": mu_poss, "mu_shots": mu_shots, "op_shots": op_shots,
        "mu_sot": mu_sot, "op_sot": op_sot,
        "mu_box_sh": mu_box_sh, "op_box_sh": op_box_sh,
        "mu_box_pct": round(mu_box_sh / max(1, len(mu_sh_ev)) * 100, 1),
        "mu_crosses": mu_crosses, "mu_acc_crosses": mu_acc_crosses,
        "mu_cross_pct": round(mu_acc_crosses / max(1, mu_crosses) * 100, 1) if pd.notna(mu_crosses) else np.nan,
        "mu_cross_ast_sh": mu_cross_ast, "mu_thru_ast_sh": mu_thru_ast,
        "mu_fb_sh": mu_fb_sh, "op_fb_sh": op_fb_sh,
        "mu_tackles": mu_tackles, "mu_eff_tackles": mu_eff_tackles,
        "mu_saves": mu_saves, "op_saves": op_saves,
        "mu_reds": ",".join(mu_reds), "op_reds": ",".join(op_reds),
        "xga_intervals": interval_str,
        "sh_15m_mu": "-".join(map(str, b_sh_mu)),
        "sh_15m_op": "-".join(map(str, b_sh_op)),
        "first_mu_sub": min(mu_sub_groups.keys()) if mu_sub_groups else np.nan,
    })

    # Full detailed text dossier for ALL 26/27 matches (14 EPL + 5 UCL = 19 games)
    if comp in ("EPL_2627", "UCL_2627"):
        lines = []
        rnd_lbl = f"GW{int(rnd)}" if pd.notna(rnd) else "UCL"
        lines.append(f"### [{comp} {rnd_lbl}] {dt} | {ha.upper()} vs {opp} | {mu_g}-{op_g} | Era: {era} | Form: {mu_form} vs {op_form}")
        lines.append(f"  Stats: Poss {mu_poss}% | Sh {mu_shots:.0f}({mu_box_sh}box)-{op_shots:.0f}({op_box_sh}box) | SOT {mu_sot:.0f}-{op_sot:.0f} | Cross {mu_crosses:.0f}({mu_acc_crosses:.0f}acc) | Tkl {mu_tackles:.0f}({mu_eff_tackles:.0f}eff) | Saves {mu_saves:.0f}-{op_saves:.0f}")
        lines.append(f"  xG ({xg_src}): {mu_xg:.2f} vs {op_xg:.2f} (xGD {mu_xg-op_xg:+.2f}) | Reds: MU[{','.join(mu_reds)}] OPP[{','.join(op_reds)}]")
        lines.append(f"  15m Shots MU: {b_sh_mu} | OPP: {b_sh_op}")
        if interval_str:
            lines.append(f"  Opta Telescoping xGA: {interval_str}")
        lines.append("  Starting XI: " + ", ".join(f"{a}({p})" for _, a, p in mu_starters))
        lines.append("  Goals:")
        for e in events:
            if e["type"] == "GOAL":
                lines.append(f"    [{e['clk']:>5}] ({e['team']}|{classify_goal_text(e['txt'])}) {e['txt']}")
        lines.append("  MU Subs (Pre15 -> Post15):")
        for s in sub_summary_strs:
            lines.append(f"    {s}")
        if len(fpl_match_df) >= 11:
            fpl_match_df["xg_f"] = fpl_match_df["expected_goals"].astype(float)
            fpl_match_df["xa_f"] = fpl_match_df["expected_assists"].astype(float)
            top_xg = fpl_match_df.sort_values("xg_f", ascending=False).head(4)
            top_xa = fpl_match_df.sort_values("xa_f", ascending=False).head(3)
            top_def = fpl_match_df.sort_values("defensive_contribution", ascending=False).head(4)
            bot_bps = fpl_match_df.sort_values("bps", ascending=True).head(3)
            gk = fpl_match_df[fpl_match_df["pos_short"]=="GKP"]
            lines.append("  Opta Top xG: " + ", ".join(f"{r['web_name']}({r['goals_scored']}G/{r['xg_f']:.2f}xG)" for _, r in top_xg.iterrows()))
            lines.append("  Opta Top xA: " + ", ".join(f"{r['web_name']}({r['assists']}A/{r['xa_f']:.2f}xA)" for _, r in top_xa.iterrows()))
            lines.append("  Opta Top DefC: " + ", ".join(f"{r['web_name']}(DefC {r['defensive_contribution']}, Tkl {r['tackles']}, CBI {r['clearances_blocks_interceptions']}, Rec {r['recoveries']})" for _, r in top_def.iterrows()))
            lines.append("  Opta Bottom BPS: " + ", ".join(f"{r['web_name']}(BPS {r['bps']}, min {r['minutes']}, xGC {r['expected_goals_conceded']})" for _, r in bot_bps.iterrows()))
            if len(gk) > 0:
                g = gk.iloc[0]
                lines.append(f"  Opta GK: {g['web_name']} Saves={g['saves']}, GC={g['goals_conceded']}, xGC={g['expected_goals_conceded']}, BPS={g['bps']}")
        detailed_2627_text.append("\n".join(lines))

df_m = pd.DataFrame(match_records)
df_g = pd.DataFrame(goal_records)
df_s = pd.DataFrame(sub_records)
df_int = pd.DataFrame(fpl_interval_records)

df_m.to_csv(os.path.join(OUT, "manutd_57_matches_master.csv"), index=False)
df_g.to_csv(os.path.join(OUT, "manutd_57_goals_taxonomy.csv"), index=False)
df_s.to_csv(os.path.join(OUT, "manutd_57_subs_impact.csv"), index=False)
df_int.to_csv(os.path.join(OUT, "manutd_2627_telescoping_xga.csv"), index=False)

with open(os.path.join(OUT, "dossier_19_matches_2627.txt"), "w") as f:
    f.write("\n\n".join(detailed_2627_text))

print("=== MASTER EXPORT COMPLETE ===")
print(f"Matches: {len(df_m)}, Goals: {len(df_g)}, Subs: {len(df_s)}, xGA intervals: {len(df_int)}")

print("\n=== ERA SUMMARY (EPL ONLY) ===")
epl = df_m[df_m["comp"].isin(["EPL_2526", "EPL_2627"])].copy()
for era in ["Amorim_2526", "Fletcher_2526", "Carrick_2526", "Carrick_2627", "Pochettino_2627"]:
    sub = epl[epl["era"]==era]
    if len(sub)==0: continue
    print(f"{era:16s} n={len(sub):2d} | PPG={sub['pts'].mean():.2f} | GF={sub['mu_g'].mean():.2f} GA={sub['op_g'].mean():.2f} GD={sub['gd'].mean():+.2f} | xG={sub['mu_xg'].mean():.2f} xGA={sub['op_xg'].mean():.2f} xGD={sub['xgd'].mean():+.2f} | G-xG={(sub['mu_g']-sub['mu_xg']).mean():+.2f} GA-xGA={(sub['op_g']-sub['op_xg']).mean():+.2f} | Cross={sub['mu_crosses'].mean():.1f}({sub['mu_cross_pct'].mean():.1f}%) | Box%={sub['mu_box_pct'].mean():.1f}% | Tkl={sub['mu_tackles'].mean():.1f} | 1stSub={sub['first_mu_sub'].mean():.1f}'")

print("\n=== CONCEDED GOAL TAXONOMY BY ERA (EPL) ===")
cg = df_g[(df_g["comp"].isin(["EPL_2526","EPL_2627"])) & (df_g["scoring_team"]=="OPP")]
print(pd.crosstab(cg["era"], cg["goal_type"], margins=True))

print("\n=== SCORED GOAL TAXONOMY BY ERA (EPL) ===")
sg = df_g[(df_g["comp"].isin(["EPL_2526","EPL_2627"])) & (df_g["scoring_team"]=="MU")]
print(pd.crosstab(sg["era"], sg["goal_type"], margins=True))

print("\n=== SUBSTITUTION IMPACT BY ERA (EPL, NON-INJURY SUBS) ===")
s_epl = df_s[(df_s["comp"].isin(["EPL_2526","EPL_2627"])) & (~df_s["is_injury_sub"])]
print(s_epl.groupby("era")[["sub_min","pre_mu_sh","post_mu_sh","delta_mu_sh","pre_mu_box","post_mu_box","delta_mu_box","pre_op_sh","post_op_sh","delta_op_sh"]].mean().round(2))

print("\n=== UCL 26/27 SUMMARY ===")
ucl = df_m[df_m["comp"]=="UCL_2627"]
print(ucl[["date","era","ha","opp","mu_g","op_g","mu_xg","op_xg","mu_poss","mu_shots","op_shots","mu_crosses","mu_tackles"]].to_string(index=False))
