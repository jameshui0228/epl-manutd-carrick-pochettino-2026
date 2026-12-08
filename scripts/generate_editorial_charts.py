import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.font_manager as fm
from matplotlib.lines import Line2D

candidates = ["Apple SD Gothic Neo", "AppleGothic", "NanumGothic", "Malgun Gothic"]
avail = {f.name for f in fm.fontManager.ttflist}
chosen_font = next((c for c in candidates if c in avail), "DejaVu Sans")
print("Using font:", chosen_font)

plt.rcParams.update({
    "font.family": chosen_font,
    "axes.unicode_minus": False,
    "figure.facecolor": "#FAFAFA",
    "axes.facecolor": "#FFFFFF",
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.9,
    "grid.color": "#E2E8F0",
    "grid.linewidth": 0.7,
    "xtick.color": "#334155",
    "ytick.color": "#334155",
    "text.color": "#0F172A",
})

from pathlib import Path
REPO_ROOT = Path(__file__).resolve().parent.parent
OUT = str(REPO_ROOT / "outputs")
FIG_DIR = str(REPO_ROOT / "outputs")
FIG = FIG_DIR


df_m = pd.read_csv(os.path.join(OUT, "manutd_57_matches_master.csv"))
df_g = pd.read_csv(os.path.join(OUT, "manutd_57_goals_taxonomy.csv"))
df_int = pd.read_csv(os.path.join(OUT, "manutd_2627_telescoping_xga.csv"))
df_pl = pd.read_csv(os.path.join(OUT, "manutd_2627_player_accountability.csv"))
df_tar = pd.read_csv(os.path.join(OUT, "pochettino_2027_shortlist.csv"))

C_RED = "#C8102E"
C_NAVY = "#1E293B"
C_TEAL = "#0D9488"
C_AMBER = "#D97706"
C_GRAY = "#64748B"
C_BLUE = "#2563EB"

epl = df_m[df_m["comp"].isin(["EPL_2526", "EPL_2627"])].sort_values("date").reset_index(drop=True)
epl["idx"] = np.arange(1, len(epl) + 1)
epl["gf_m_xg"] = epl["mu_g"] - epl["mu_xg"]
epl["xga_m_ga"] = epl["op_xg"] - epl["op_g"]
epl["tot_var"] = epl["gf_m_xg"] + epl["xga_m_ga"]
epl26 = epl[epl["comp"]=="EPL_2627"].sort_values("round").reset_index(drop=True)

OPP_KR = {
    "Hull City": "헐시티", "Ipswich Town": "입스위치", "Everton": "에버턴",
    "Manchester City": "맨시티", "Fulham": "풀럼", "Tottenham Hotspur": "토트넘",
    "Leeds United": "리즈", "AFC Bournemouth": "본머스", "Chelsea": "첼시",
    "Aston Villa": "아스톤빌라", "Liverpool": "리버풀", "Brentford": "브렌트포드",
    "Newcastle United": "뉴캐슬", "Coventry City": "코번트리",
}

PLAYER_KR = {
    "Šeško": "세슈코", "Cunha": "쿠냐", "Shaw": "루크 쇼", "B.Fernandes": "브루노",
    "Tielemans": "틸레만스", "Zirkzee": "지르크제이", "Dalot": "달로트", "Mainoo": "마이누",
    "Rashford": "래시포드", "Dorgu": "도르구", "Maguire": "매과이어", "Mount": "마운트",
    "Amad": "아마드", "Mbeumo": "음뵈모", "Lammens": "람멘스", "Martinez": "마르티네스",
    "Yoro": "요로", "Andrey Santos": "안드레이 산토스", "Heaven": "헤븐",
    "Mazraoui": "마즈라위", "De Ligt": "더리흐트", "Baleba": "발레바",
}

# =========================================================================
# FIG 1: 52-Match EPL Trajectory (Polished X-ticks & Callouts)
# =========================================================================
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(15.2, 9.4), sharex=True, gridspec_kw={"height_ratios": [1.25, 1.0]})
fig.subplots_adjust(hspace=0.14, top=0.88, bottom=0.11, left=0.06, right=0.97)

era_spans = [
    (0.5, 20.5, "#F1F5F9", "아모림 (25/26 · 20G)\nPPG 1.55 | xGD +0.45"),
    (21.5, 38.5, "#FEF3C7", "캐릭 1기 (25/26 · 17G)\nPPG 2.29 | xGD +0.32 (+9.6골 초과)"),
    (38.5, 48.5, "#FEE2E2", "캐릭 2기 (26/27 · 10G)\nPPG 0.80 | xGD +0.01"),
    (48.5, 52.5, "#CCFBF1", "포체티노 (4G)\n11v11 xGD +0.17"),
]
for a, b, col, lbl in era_spans:
    ax1.axvspan(a, b, color=col, alpha=0.55, zorder=0)
    ax2.axvspan(a, b, color=col, alpha=0.55, zorder=0)
    ax1.text((a+b)/2, 4.42, lbl, ha="center", va="top", fontsize=9.3, fontweight="bold", color=C_NAVY,
             bbox=dict(boxstyle="round,pad=0.24", fc="white", ec="#CBD5E1", alpha=0.9))

for xline in [20.5, 21.5, 38.5, 48.5]:
    ax1.axvline(xline, color="#94A3B8", ls="--", lw=1.0, zorder=1)
    ax2.axvline(xline, color="#94A3B8", ls="--", lw=1.0, zorder=1)

bar_colors = [C_TEAL if v > 0 else (C_RED if v < 0 else "#94A3B8") for v in epl["gd"]]
ax1.bar(epl["idx"], epl["gd"], width=0.62, color=bar_colors, alpha=0.38, label="실제 득실차 (GD)", zorder=2)
ax1.plot(epl["idx"], epl["xgd"], color=C_NAVY, lw=2.2, marker="o", ms=4.8, mfc="white", mew=1.8, label="기대득실차 (xGD = xG - xGA)", zorder=4)
ax1.axhline(0, color="#334155", lw=1.0, zorder=2)
ax1.set_ylabel("경기당 득실차 (골)", fontsize=11, fontweight="bold")
ax1.set_ylim(-4.6, 4.75)
ax1.grid(axis="y", ls=":", alpha=0.7)
ax1.legend(loc="lower left", frameon=True, facecolor="white", framealpha=0.92, fontsize=9.5)

annots = [
    (22, 1.82, "맨시티 2-0\n(점유 31.8%)", (4, 30)),
    (23, -0.48, "아스날 3-2\n(0.71xG→3G)", (12, -34)),
    (33, -1.28, "첼시 1-0\n(0.29xG 승)", (-10, -35)),
    (39, 0.81, "1R 헐 0-2\n(크로스39)", (-2, 46)),
    (46, -0.97, "8R 본머스 0-3\n(브루노 벤치)", (-22, -38)),
    (49, -3.71, "11R 리버풀 0-4\n(요로 8' 퇴장)", (-46, -12)),
    (50, 0.02, "12R 브렌트 0-4\n(2.45xG 0골)", (-26, 30)),
    (52, 1.04, "14R 코번트리 3-1\n(포치 첫 승)", (-28, 30)),
]
for xi, yi, txt, off in annots:
    ax1.annotate(txt, xy=(xi, yi), xytext=off, textcoords="offset points",
                 fontsize=8.3, fontweight="bold", color="#0F172A", ha="center",
                 bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#64748B", lw=0.7, alpha=0.93),
                 arrowprops=dict(arrowstyle="->", color="#475569", lw=0.9))

s25 = epl[epl["comp"]=="EPL_2526"].copy()
s26 = epl[epl["comp"]=="EPL_2627"].copy()
s25["cum_fin"] = s25["gf_m_xg"].cumsum()
s25["cum_gk"] = s25["xga_m_ga"].cumsum()
s25["cum_tot"] = s25["tot_var"].cumsum()
c25_only = epl[epl["era"]=="Carrick_2526"].copy()
s26["cum_fin"] = s26["gf_m_xg"].cumsum()
s26["cum_gk"] = s26["xga_m_ga"].cumsum()
s26["cum_tot"] = s26["tot_var"].cumsum()

ax2.plot(s25["idx"], s25["cum_fin"], color=C_BLUE, lw=1.8, ls="--", label="시즌 누적 결정력 편차 (GF - xG)")
ax2.plot(s25["idx"], s25["cum_gk"], color=C_AMBER, lw=1.8, ls=":", label="시즌 누적 수비·GK 편차 (xGA - GA)")
ax2.plot(s25["idx"], s25["cum_tot"], color=C_NAVY, lw=2.6, label="25/26 누적 총 편차 (GD - xGD)")
ax2.plot(s26["idx"], s26["cum_fin"], color=C_BLUE, lw=1.8, ls="--")
ax2.plot(s26["idx"], s26["cum_gk"], color=C_AMBER, lw=1.8, ls=":")
ax2.plot(s26["idx"], s26["cum_tot"], color=C_RED, lw=2.8, label="26/27 누적 총 편차 (GD - xGD)")

ax2.fill_between(c25_only["idx"], s25.loc[c25_only.index, "cum_tot"], -5.0,
                 where=s25.loc[c25_only.index, "cum_tot"] > -5.0, color=C_AMBER, alpha=0.14)
ax2.fill_between(s26["idx"], s26["cum_tot"], 0, color=C_RED, alpha=0.14)
ax2.axhline(0, color="#334155", lw=1.0)
ax2.set_ylabel("시즌 누적 편차 (골)", fontsize=11, fontweight="bold")
ax2.set_xlabel("25/26 ~ 26/27 EPL 경기 순번 (총 52경기 · 25/26 38G + 26/27 14G)", fontsize=10.5, fontweight="bold", labelpad=8)
ax2.grid(axis="y", ls=":", alpha=0.7)
ax2.legend(loc="lower left", ncol=2, frameon=True, facecolor="white", framealpha=0.92, fontsize=8.8)

ax2.annotate("캐릭 25/26 17경기 구간\n기대치 대비 +9.63골 초과\n(득점 +6.02, 실점 방어 +3.61)",
             xy=(38, s25["cum_tot"].iloc[-1]), xytext=(28.5, 4.4),
             fontsize=8.9, fontweight="bold", color="#92400E",
             bbox=dict(boxstyle="round,pad=0.3", fc="#FFFBEB", ec=C_AMBER, lw=1.1),
             arrowprops=dict(arrowstyle="->", color=C_AMBER, lw=1.3))
ax2.annotate("26/27 14경기 누적\n기대치 대비 -8.90골 손실\n(결정력 -6.70, 실점 편차 -2.20)",
             xy=(52, s26["cum_tot"].iloc[-1]), xytext=(41.8, -9.8),
             fontsize=8.9, fontweight="bold", color="#991B1B",
             bbox=dict(boxstyle="round,pad=0.3", fc="#FEF2F2", ec=C_RED, lw=1.1),
             arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.3))

# Clean well-spaced X-ticks (zero collision!)
tick_idx = [1, 10, 19, 23, 30, 37, 40, 44, 48, 52]
tick_lbl = ["25/26\n1R", "10R", "20R\n아모림끝", "22R\n캐릭시작", "30R", "38R\n3위마감", "26/27\n1R 헐", "6R\n토트넘", "10R 빌라\n(캐릭경질)", "14R\n코번트리"]
ax2.set_xticks(tick_idx)
ax2.set_xticklabels(tick_lbl, fontsize=8.7)

fig.suptitle("맨체스터 유나이티드 최근 52경기 EPL 흐름: 25/26 3위 반등에서 26/27 19위 추락까지",
             fontsize=15.5, fontweight="bold", y=0.96, color=C_NAVY)
fig.text(0.5, 0.918, "상단: 경기별 기대득실차(xGD) vs 실제 득실차(GD)  |  하단: 시즌별 누적 결정력·수비 편차 (xG 출처: 공식 FPL Opta 26/27 · xgmind 25/26, 교차검증 r=0.9999)",
         ha="center", fontsize=10, color="#475569")
fig.text(0.97, 0.015, "Data: Official Premier League FPL Opta API, ESPN Match Logs, Football-Data, xgmind | KU-SDA 분석 (2026년 12월 기준)",
         ha="right", fontsize=8.3, color="#64748B")
fig.savefig(os.path.join(FIG_DIR, "fig1_regime_trajectory_57matches.png"), dpi=260)
plt.close(fig)

# =========================================================================
# FIG 2: Telescoping Opta xGA Heatmap + Conceded Goal DNA Shift (Polished)
# =========================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.8, 8.4), gridspec_kw={"width_ratios": [1.55, 1.0]})
fig.subplots_adjust(wspace=0.22, top=0.86, bottom=0.17, left=0.15, right=0.96)

mat = np.zeros((len(epl26), 6))
bins = [(0,15),(15,30),(30,45),(45,60),(60,75),(75,90)]
for i, r in epl26.iterrows():
    rnd = r["round"]
    segs = df_int[df_int["round"]==rnd]
    for _, sg in segs.iterrows():
        ts, te, val = sg["t_start"], sg["t_end"], sg["xGA_seg"]
        dur = max(1, te - ts)
        for j, (b0, b1) in enumerate(bins):
            ov = max(0, min(te, b1) - max(ts, b0))
            if ov > 0:
                mat[i, j] += val * (ov / dur)

im = ax1.imshow(mat, cmap="YlOrRd", aspect="auto", vmin=0, vmax=1.15)
y_labels = []
for _, r in epl26.iterrows():
    tag = "포치" if r["era"]=="Pochettino_2627" else "캐릭"
    ha_k = "H" if r["ha"]=="home" else "A"
    ok = OPP_KR.get(r["opp"], r["opp"])
    y_labels.append(f"{int(r['round']):2d}R {ok}({ha_k}) {int(r['mu_g'])}-{int(r['op_g'])} [{tag}]")

ax1.set_yticks(np.arange(len(epl26)))
ax1.set_yticklabels(y_labels, fontsize=9.3, fontweight="bold")
ax1.set_xticks(np.arange(6))
ax1.set_xticklabels(["0-15'", "15-30'", "30-45'", "45-60'", "60-75'", "75-90+'"], fontsize=9.8, fontweight="bold")
ax1.axhline(9.5, color=C_TEAL, lw=2.8, ls="-")

# Clean right-edge boundary tag outside colorbar-free gap? Row labels already display [캐릭]/[포치] cleanly.

cg26 = df_g[(df_g["comp"]=="EPL_2627") & (df_g["scoring_team"]=="OPP")].copy()
for i, r in epl26.iterrows():
    dt = r["date"]
    mg = cg26[cg26["date"]==dt]
    for j, (b0, b1) in enumerate(bins):
        val = mat[i, j]
        ng = ((mg["min"] >= b0) & (mg["min"] < b1)).sum() if j < 5 else (mg["min"] >= 75).sum()
        txt_col = "white" if val >= 0.62 else "#0F172A"
        star = " ★"*ng if ng > 0 else ""
        ax1.text(j, i, f"{val:.2f}{star}", ha="center", va="center", fontsize=8.5,
                 fontweight="bold" if (ng > 0 or val >= 0.45) else "normal", color=txt_col)

cbar = fig.colorbar(im, ax=ax1, fraction=0.032, pad=0.02)
cbar.set_label("구간별 허용 기대실점 (Opta 교체 시점 역산)", fontsize=9)
ax1.set_title("① 26/27 EPL 14경기 15분 단위 기대실점(xGA) & 실점(★) 분포\n(선수별 교체 시점 Opta xGC 차분 역산 — 후반 70분 이후 실점 집중)",
              fontsize=11.2, fontweight="bold", pad=10, color=C_NAVY)

cg_epl = df_g[(df_g["comp"].isin(["EPL_2526","EPL_2627"])) & (df_g["scoring_team"]=="OPP")].copy()
def group_gtype(t):
    if t in ("Corner", "SetPiece_FK"): return "세트피스 (코너·FK)"
    if t in ("FastBreak", "ThroughBall"): return "역습·스루패스 (뒷공간)"
    if t in ("OpenPlay_Box", "OpenPlay_Cross"): return "오픈플레이 박스 안"
    if t == "Penalty": return "페널티킥 (PK)"
    return "기타 (중거리·자책)"

cg_epl["grp"] = cg_epl["goal_type"].map(group_gtype)
eras_ord = ["Carrick_2526", "Carrick_2627", "Pochettino_2627"]
era_lbls = ["캐릭 25/26\n(17G · 17실점*)", "캐릭 26/27\n(10G · 19실점)", "포체티노 26/27\n(4G · 11실점)"]
grps = ["세트피스 (코너·FK)", "역습·스루패스 (뒷공간)", "오픈플레이 박스 안", "페널티킥 (PK)", "기타 (중거리·자책)"]
g_cols = [C_AMBER, C_RED, "#334155", "#7C3AED", "#94A3B8"]

ct = pd.crosstab(cg_epl["era"], cg_epl["grp"]).reindex(index=eras_ord, columns=grps, fill_value=0)
ct_pct = ct.div(ct.sum(axis=1), axis=0) * 100

bottom = np.zeros(len(eras_ord))
x_pos = np.arange(len(eras_ord))
for g, gc in zip(grps, g_cols):
    vals = ct_pct[g].values
    cnts = ct[g].values
    ax2.bar(x_pos, vals, bottom=bottom, width=0.56, color=gc, edgecolor="white", lw=1.2, label=g)
    for k in range(len(eras_ord)):
        if vals[k] >= 9:
            ax2.text(x_pos[k], bottom[k] + vals[k]/2, f"{vals[k]:.1f}%\n({cnts[k]}골)",
                     ha="center", va="center", color="white", fontsize=8.8, fontweight="bold")
    bottom += vals

ax2.set_xticks(x_pos)
ax2.set_xticklabels(era_lbls, fontsize=9.8, fontweight="bold")
ax2.set_ylabel("실점 유형 비중 (%)", fontsize=10.5, fontweight="bold")
ax2.set_ylim(0, 108)
ax2.grid(axis="y", ls=":", alpha=0.6)
ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.115), ncol=2, frameon=True, facecolor="white", fontsize=8.6)
ax2.set_title("② 감독 체제별 실점 경로 변화 (EPL)\n캐릭 26/27 '세트피스(31.6%)' → 포체티노 '뒷공간 역습·스루패스(36.4%)'",
              fontsize=11.2, fontweight="bold", pad=10, color=C_NAVY)

fig.suptitle("맨유는 언제, 어떻게 실점하는가: 시간대별 기대실점(xGA)과 실점 유형 변화",
             fontsize=15, fontweight="bold", y=0.955, color=C_NAVY)
fig.text(0.96, 0.012, "*캐릭 25/26 17실점은 ESPN 문자중계 완비 16경기 기준(26.02.10 웨스트햄 1실점 중계 누락 제외) | Data: Official FPL Opta & ESPN Raw Commentary",
         ha="right", fontsize=8.1, color="#64748B")
fig.savefig(os.path.join(FIG_DIR, "fig2_telescoping_xga_and_subs.png"), dpi=260)
plt.close(fig)

# =========================================================================
# FIG 3: Tactical DNA Shift — Cross Volume vs Box Share & Tackles (Polished)
# =========================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6.9))
fig.subplots_adjust(wspace=0.22, top=0.84, bottom=0.13, left=0.07, right=0.96)

sub3 = epl[epl["era"].isin(["Carrick_2526", "Carrick_2627", "Pochettino_2627"])].copy()
sub3 = sub3[sub3["mu_box_pct"] > 0]

style_map = {
    "Carrick_2526": (C_AMBER, "o", "캐릭 25/26 (평균 크로스 15.0 · 박스안 60.2%*)"),
    "Carrick_2627": (C_RED, "s", "캐릭 26/27 (평균 크로스 20.8 · 박스안 52.0%)"),
    "Pochettino_2627": (C_TEAL, "D", "포체티노 26/27 (평균 크로스 11.0 · 박스안 56.0%)"),
}
for era, (col, mk, lbl) in style_map.items():
    d_ = sub3[sub3["era"]==era]
    ax1.scatter(d_["mu_crosses"], d_["mu_box_pct"], s=d_["mu_shots"]*5.5 + 30,
                color=col, marker=mk, alpha=0.82, edgecolors="#0F172A", lw=0.8, label=lbl, zorder=4)

call3 = [
    ("2026-01-17", "25/26 맨시티 2-0\n(크로스10 · 박스91%)", (58, -8)),
    ("2026-08-22", "1R 헐 0-2\n(크로스39 · 성공23%)", (-42, 18)),
    ("2026-09-20", "5R 풀럼 1-1\n(크로스31)", (10, 22)),
    ("2026-11-08", "10R 빌라 4-4\n(크로스30 · 성공17%)", (-28, -28)),
    ("2026-09-13", "4R 맨시티 0-1\n(상대퇴장 · 박스38%)", (-6, -28)),
    ("2026-12-05", "14R 코번트리 3-1\n(크로스5 · 성공80%!)", (52, 26)),
]
for dt, txt, off in call3:
    r = sub3[sub3["date"]==dt]
    if len(r):
        r = r.iloc[0]
        ax1.annotate(txt, xy=(r["mu_crosses"], r["mu_box_pct"]), xytext=off, textcoords="offset points",
                     fontsize=8.3, fontweight="bold", ha="center",
                     bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="#64748B", alpha=0.94),
                     arrowprops=dict(arrowstyle="->", color="#475569", lw=0.9))

ax1.axvline(20, color=C_RED, ls="--", lw=1.0, alpha=0.6)
ax1.text(20.6, 93, "크로스 과다 구간 (20회+)", fontsize=8.5, color=C_RED, fontweight="bold")
ax1.set_xlabel("경기당 크로스 시도 횟수 (원 크기 = 총 슈팅 수)", fontsize=10.5, fontweight="bold")
ax1.set_ylabel("전체 슈팅 중 박스 안 슈팅 비중 (%)", fontsize=10.5, fontweight="bold")
ax1.set_xlim(2, 43)
ax1.set_ylim(20, 99)
ax1.grid(ls=":", alpha=0.7)
ax1.legend(loc="lower left", frameon=True, facecolor="white", fontsize=8.6)
ax1.set_title("① 공격 전개 비교: 타깃맨 없는 크로스 의존 → 중앙 침투 중심 전환", fontsize=11.3, fontweight="bold", pad=10, color=C_NAVY)

x14 = np.arange(len(epl26))
w = 0.38
ax2.bar(x14 - w/2, epl26["mu_crosses"], width=w, color=[C_RED if e=="Carrick_2627" else C_TEAL for e in epl26["era"]],
        alpha=0.85, label="크로스 시도 (회)")
ax2.bar(x14 + w/2, epl26["mu_tackles"], width=w, color=C_NAVY, alpha=0.72, label="팀 태클 시도 (압박 강도)")
ax2.axvline(9.5, color=C_TEAL, ls="--", lw=2.0)
ax2.text(4.5, 39.5, "캐릭 26/27 (10G)\n평균 크로스 20.8 | 태클 17.6", ha="center", va="top", fontsize=9, fontweight="bold",
         color=C_RED, bbox=dict(boxstyle="round,pad=0.25", fc="#FEF2F2", ec=C_RED))
ax2.text(11.6, 39.5, "포체티노 (4G)\n크로스 11.0 (-47%)\n태클 19.5 (+11%)", ha="center", va="top", fontsize=9, fontweight="bold",
         color=C_TEAL, bbox=dict(boxstyle="round,pad=0.25", fc="#F0FDFA", ec=C_TEAL))

short_opp = ["1R\n헐", "2R\n입스", "3R\n에버", "4R\n맨시", "5R\n풀럼", "6R\n토트", "7R\n리즈", "8R\n본머", "9R\n첼시", "10R\n빌라", "11R\n리버", "12R\n브렌", "13R\n뉴캐", "14R\n코번"]
ax2.set_xticks(x14)
ax2.set_xticklabels(short_opp, fontsize=8.4, fontweight="bold")
ax2.set_ylabel("경기당 횟수 (회)", fontsize=10.5, fontweight="bold")
ax2.set_ylim(0, 42)
ax2.grid(axis="y", ls=":", alpha=0.7)
ax2.legend(loc="upper right", bbox_to_anchor=(0.99, 0.78), frameon=True, facecolor="white", fontsize=8.8)
ax2.set_title("② 26/27 EPL 14경기 크로스 시도 vs 팀 태클: 코번트리전 '크로스 5 · 태클 22'", fontsize=11.3, fontweight="bold", pad=10, color=C_NAVY)

fig.suptitle("공격과 압박의 변화: 캐릭의 '측면 크로스 의존'에서 포체티노의 '전방 압박·중앙 침투'로",
             fontsize=15, fontweight="bold", y=0.95, color=C_NAVY)
fig.text(0.96, 0.015, "*캐릭 25/26 박스안 비중은 문자중계 완비 16경기 평균 | Data: ESPN Boxscore & Play-by-Play Logs", ha="right", fontsize=8.2, color="#64748B")
fig.savefig(os.path.join(FIG_DIR, "fig3_tactical_dna_crosses_vs_press.png"), dpi=260)
plt.close(fig)

# =========================================================================
# FIG 4: Player Accountability Matrix (ZERO missing glyphs — crisp Korean!)
# =========================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 7.2))
fig.subplots_adjust(wspace=0.28, top=0.84, bottom=0.12, left=0.12, right=0.96)

fin_df = df_pl[df_pl["xG"] >= 0.35].sort_values("G_m_xG", ascending=True).copy()
cols_f = [C_RED if v < -0.5 else ("#F59E0B" if v < 0 else C_TEAL) for v in fin_df["G_m_xG"]]
y_f = np.arange(len(fin_df))
ax1.barh(y_f, fin_df["G_m_xG"], color=cols_f, height=0.65, alpha=0.88, edgecolor="#0F172A", lw=0.5)
ax1.axvline(0, color="#0F172A", lw=1.1)
ax1.set_yticks(y_f)
ax1.set_yticklabels([f"{PLAYER_KR.get(r['web_name'], r['web_name'])} ({int(r['G'])}G / {r['xG']:.2f}xG)" for _, r in fin_df.iterrows()], fontsize=9.3, fontweight="bold")
for k, (_, r) in enumerate(fin_df.iterrows()):
    v = r["G_m_xG"]
    ax1.text(v + (-0.05 if v < 0 else 0.05), k, f"{v:+.2f}", va="center", ha="right" if v < 0 else "left", fontsize=8.8, fontweight="bold")
ax1.set_xlim(-1.95, 1.05)
ax1.set_xlabel("결정력 편차 (실제 득점 - Opta xG)", fontsize=10.5, fontweight="bold")
ax1.grid(axis="x", ls=":", alpha=0.7)
ax1.set_title("① 찬스(리그 5위 · 24.7xG)를 못 살린 공격진: 개인별 득점 - xG\n팀 합계 -6.70 (리그 18위) · 음뵈모·아마드·마운트 3명 합계 -4.30골",
              fontsize=11, fontweight="bold", pad=10, color=C_NAVY)

yoy = df_pl.dropna(subset=["bps90_diff"]).sort_values("bps90_diff", ascending=True).copy()
y_y = np.arange(len(yoy))
pos_colors = {"DEF": C_RED, "GK": C_AMBER, "MID": C_BLUE, "FWD": C_TEAL}
cols_y = [pos_colors.get(p, C_GRAY) for p in yoy["pos"]]
ax2.barh(y_y, yoy["bps90_diff"], color=cols_y, height=0.68, alpha=0.88, edgecolor="#0F172A", lw=0.5)
ax2.axvline(0, color="#0F172A", lw=1.1)
ax2.set_yticks(y_y)
ax2.set_yticklabels([f"{PLAYER_KR.get(r['web_name'], r['web_name'])} [{r['pos']}]" for _, r in yoy.iterrows()], fontsize=9.1, fontweight="bold")
for k, (_, r) in enumerate(yoy.iterrows()):
    v = r["bps90_diff"]
    ax2.text(v + (-0.35 if v < 0 else 0.35), k, f"{v:+.1f}", va="center", ha="right" if v < 0 else "left", fontsize=8.4, fontweight="bold")
ax2.set_xlim(-18.5, 9.5)
ax2.set_xlabel("25/26 대비 26/27 90분당 Opta BPS 증감", fontsize=10.5, fontweight="bold")
ax2.grid(axis="x", ls=":", alpha=0.7)
ax2.axhspan(-0.5, 6.5, color=C_RED, alpha=0.08, zorder=0)
ax2.text(-18.0, 6.1, "▼ 하위 7명 중 7명 전원 수비수(DEF)!", fontsize=9.2, fontweight="bold", color="#991B1B",
         bbox=dict(boxstyle="round,pad=0.22", fc="#FEF2F2", ec=C_RED))
leg_el = [mpatches.Patch(color=C_RED, label="수비수 (DEF)"), mpatches.Patch(color=C_AMBER, label="골키퍼 (GK)"),
          mpatches.Patch(color=C_BLUE, label="미드필더 (MID)"), mpatches.Patch(color=C_TEAL, label="공격수 (FWD)")]
ax2.legend(handles=leg_el, loc="lower right", frameon=True, facecolor="white", fontsize=8.5)
ax2.set_title("② 지난 시즌 대비 90분당 Opta BPS 변화\n미드필더·공격수는 유지·상승한 반면, 수비수 7명만 동반 하락",
              fontsize=11, fontweight="bold", pad=10, color=C_NAVY)

fig.suptitle("무엇이 문제였나: 공격진 결정력 부진(-6.70골)과 수비진 7명 동반 하락",
             fontsize=15, fontweight="bold", y=0.95, color=C_NAVY)
fig.text(0.96, 0.015, "Data: Official Premier League FPL Opta API (2025/26 vs 2026/27 GW14, min >= 180분) | 주요 주전 부상 이탈: 우가르테 0분 · 세슈코 76분 · 발레바 232분 · 더리흐트 256분",
         ha="right", fontsize=8.2, color="#64748B")
fig.savefig(os.path.join(FIG_DIR, "fig4_player_accountability_matrix.png"), dpi=260)
plt.close(fig)

# =========================================================================
# FIG 5: Root-Cause Waterfall (Already 10/10 — keep exact)
# =========================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6.8))
fig.subplots_adjust(wspace=0.20, top=0.83, bottom=0.14, left=0.07, right=0.96)

labels1 = ["캐릭 25/26\n실제 GD/G", "공격 창출\n(ΔxG)", "수비 허용 증가\n(-ΔxGA)", "결정력 반전\n(Δ(GF-xG))", "실점 운 반전\n(Δ(xGA-GA))", "캐릭 26/27\n실제 GD/G"]
vals1 = [0.88, 0.21, -0.52, -0.75, -0.32, -0.50]
starts1 = [0.0, 0.88, 1.09, 0.57, -0.18, 0.0]
cols1 = [C_AMBER, C_TEAL, C_RED, "#991B1B", "#EA580C", C_NAVY]

x1 = np.arange(len(labels1))
for i in range(len(labels1)):
    if i in (0, 5):
        ax1.bar(x1[i], vals1[i], width=0.58, color=cols1[i], edgecolor="#0F172A", lw=0.8, zorder=3)
        ax1.text(x1[i], vals1[i] + (0.06 if vals1[i] >= 0 else -0.11), f"{vals1[i]:+.2f}", ha="center", va="center", fontsize=10, fontweight="bold")
    else:
        ax1.bar(x1[i], vals1[i], bottom=starts1[i], width=0.58, color=cols1[i], alpha=0.88, edgecolor="#0F172A", lw=0.8, zorder=3)
        ax1.text(x1[i], starts1[i] + vals1[i]/2, f"{vals1[i]:+.2f}", ha="center", va="center", color="white", fontsize=9.8, fontweight="bold")
        ax1.plot([x1[i-1]+0.29, x1[i]-0.29], [starts1[i], starts1[i]], color="#64748B", ls="--", lw=0.9)

ax1.plot([x1[4]+0.29, x1[5]-0.29], [-0.50, -0.50], color="#64748B", ls="--", lw=0.9)
ax1.axhline(0, color="#0F172A", lw=1.1)
ax1.set_xticks(x1)
ax1.set_xticklabels(labels1, fontsize=8.8, fontweight="bold")
ax1.set_ylabel("경기당 득실차 기여 (골/경기)", fontsize=10.5, fontweight="bold")
ax1.set_ylim(-0.95, 1.35)
ax1.grid(axis="y", ls=":", alpha=0.7)
ax1.set_title("① 캐릭 25/26 → 26/27 득실차 하락 분해 (총 -1.38골/경기)\n결정력 반전(-0.75) > 수비 허용 증가(-0.52) > 실점 운 반전(-0.32)",
              fontsize=10.8, fontweight="bold", pad=10, color=C_NAVY)

labels2 = ["포체티노 11v11\n기대득실(xGD)", "결정력 부진\n(GF - xG)", "GK/수비 실점편차\n(xGA - GA)", "포체티노 11v11\n실제 GD/G (3G)", "안필드 8' 퇴장\n왜곡 (FA 철회)", "포체티노 전체\n실제 GD/G (4G)"]
vals2 = [0.17, -0.70, -0.47, -1.00, -0.75, -1.75]
starts2 = [0.0, 0.17, -0.53, 0.0, -1.00, 0.0]
cols2 = [C_TEAL, "#991B1B", "#EA580C", "#475569", "#7C3AED", C_NAVY]

x2 = np.arange(len(labels2))
for i in range(len(labels2)):
    if i in (0, 3, 5):
        ax2.bar(x2[i], vals2[i], width=0.58, color=cols2[i], edgecolor="#0F172A", lw=0.8, zorder=3)
        ax2.text(x2[i], vals2[i] + (0.08 if vals2[i] >= 0 else -0.12), f"{vals2[i]:+.2f}", ha="center", va="center", fontsize=10, fontweight="bold")
    else:
        ax2.bar(x2[i], vals2[i], bottom=starts2[i], width=0.58, color=cols2[i], alpha=0.88, edgecolor="#0F172A", lw=0.8, zorder=3)
        ax2.text(x2[i], starts2[i] + vals2[i]/2, f"{vals2[i]:+.2f}", ha="center", va="center", color="white", fontsize=9.8, fontweight="bold")
        if i > 0:
            ax2.plot([x2[i-1]+0.29, x2[i]-0.29], [starts2[i], starts2[i]], color="#64748B", ls="--", lw=0.9)

ax2.plot([x2[2]+0.29, x2[3]-0.29], [-1.00, -1.00], color="#64748B", ls="--", lw=0.9)
ax2.plot([x2[4]+0.29, x2[5]-0.29], [-1.75, -1.75], color="#64748B", ls="--", lw=0.9)
ax2.axhline(0, color="#0F172A", lw=1.1)
ax2.set_xticks(x2)
ax2.set_xticklabels(labels2, fontsize=8.8, fontweight="bold")
ax2.set_ylim(-2.15, 0.55)
ax2.grid(axis="y", ls=":", alpha=0.7)
ax2.set_title("② 포체티노 초반 4경기 성적 분해 (11대11 xGD +0.17 vs 전체 GD -1.75)\n기대득실(+0.17)은 반등했으나 결정력·실점 운(-1.17)과 8분 퇴장(-0.75)이 겹침",
              fontsize=10.8, fontweight="bold", pad=10, color=C_NAVY)

fig.suptitle("26/27 맨유 부진의 원인 분해: 경기력 하락 vs 결정력·실점 운 vs 퇴장 변수",
             fontsize=15, fontweight="bold", y=0.95, color=C_NAVY)
fig.text(0.96, 0.015, "Data: Official FPL Opta (26/27 EPL 14G) & xgmind (25/26 EPL 17G) | 모든 항목은 경기당 골(Goals/Game) 기준 정확 항등 분해",
         ha="right", fontsize=8.2, color="#64748B")
fig.savefig(os.path.join(FIG_DIR, "fig5_root_cause_waterfall.png"), dpi=260)
plt.close(fig)

# =========================================================================
# FIG 6: Squad Press-Fit Audit & 2027 Recruitment Map (ZERO overlaps/missing glyphs!)
# =========================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.8, 7.2), gridspec_kw={"width_ratios": [1.05, 1.35]})
fig.subplots_adjust(wspace=0.22, top=0.83, bottom=0.14, left=0.06, right=0.96)

mu_audit = [
    ("브루노", 13, 18, 20, "핵심 엔진", (0, 0.45)),
    ("마운트", 14, 19, 17, "핵심 엔진", (0, 0.45)),
    ("음뵈모", 15, 17, 15, "핵심 엔진", (0, 0.44)),
    ("세슈코(부상)", 17, 15, 15, "부상 이탈", (0, 0.44)),
    ("쿠냐", 15, 15, 14, "핵심 엔진", (0.48, 0.28)),
    ("도르구", 17, 16, 15, "핵심 엔진", (0, 0.44)),
    ("우가르테(부상)", 13, 17, 17, "부상 이탈", (0, -0.52)),
    ("발레바(부상)", 15, 14, 15, "부상 이탈", (0, -0.48)),
    ("달로트", 15, 15, 16, "핵심 엔진", (-0.52, -0.15)),
    ("요로(부상)", 17, 13, 14, "부상 이탈", (0, -0.48)),
    ("아마드", 14, 16, 15, "핵심 엔진", (0, -0.48)),
    ("산토스", 13, 15, 14, "핵심 엔진", (0, 0.42)),
    ("마이누", 13, 14, 14, "핵심 엔진", (0, -0.46)),
    ("쇼(내구10)", 14, 13, 14, "속도·활동량 한계", (0, 0.42)),
    ("틸레만스", 12, 13, 13, "속도·활동량 한계", (0, 0.42)),
    ("마르티네스", 12, 15, 15, "속도·활동량 한계", (0, 0.42)),
    ("매과이어", 12, 12, 15, "속도·활동량 한계", (0, -0.48)),
    ("지르크제이", 14, 12, 14, "속도·활동량 한계", (0, -0.46)),
    ("래시포드(부상)", 17, 10, 14, "속도·활동량 한계", (0, -0.48)),
]
cat_col = {"핵심 엔진": C_TEAL, "부상 이탈": C_AMBER, "속도·활동량 한계": C_RED}
ax1.axvspan(11, 13.5, color=C_RED, alpha=0.07)
ax1.axhspan(8.8, 13.5, color=C_RED, alpha=0.07)
for nm, pc, wr, st, ct, (dx, dy) in mu_audit:
    ax1.scatter(pc, wr, s=st*14, color=cat_col[ct], alpha=0.86, edgecolors="#0F172A", lw=0.8, zorder=4)
    ax1.text(pc+dx, wr+dy, nm, fontsize=8.3, fontweight="bold", ha="center", va="center", color="#0F172A")

ax1.axvline(13.5, color="#94A3B8", ls="--", lw=1.0)
ax1.axhline(13.5, color="#94A3B8", ls="--", lw=1.0)
ax1.text(17.8, 20.1, "전방 압박 적합 구간", ha="right", va="top", fontsize=9, fontweight="bold", color=C_TEAL)
ax1.text(11.2, 9.1, "스피드·활동량 한계 구간", ha="left", va="bottom", fontsize=9, fontweight="bold", color=C_RED)
ax1.set_xlim(11.0, 18.2)
ax1.set_ylim(8.8, 20.5)
ax1.set_xlabel("스피드 / 주력 (FM27 Pace · 하이라인 복귀력)", fontsize=10.2, fontweight="bold")
ax1.set_ylabel("활동량 / 압박 의지 (FM27 Work Rate)", fontsize=10.2, fontweight="bold")
ax1.grid(ls=":", alpha=0.7)
leg1 = [Line2D([0],[0], marker="o", color="w", mfc=C_TEAL, ms=8.5, label="압박 전술 적합"),
        Line2D([0],[0], marker="o", color="w", mfc=C_AMBER, ms=8.5, label="적격이나 부상 이탈"),
        Line2D([0],[0], marker="o", color="w", mfc=C_RED, ms=8.5, label="스피드·활동량 한계")]
ax1.legend(handles=leg1, loc="upper left", frameon=True, facecolor="white", framealpha=0.93, fontsize=8.3)
ax1.set_title("① 현 맨유 스쿼드의 압박·수비라인 속도 적합도 점검\n(원 크기 = 스태미나 · 매과이어·마르티네스·틸레만스 스피드 한계)",
              fontsize=10.8, fontweight="bold", pad=10, color=C_NAVY)

# Right: Curated actionable 2027 targets with clean Korean+ASCII names & ZERO overlaps!
targets_vis = [
    # (Korean Label, TM_M, Fit, Role, (dx, dy))
    ("배시 (풀럼)", 28, 15.52, "LB_Specialist", (3.8, 0.04)),
    ("미첼 (팰리스)", 25, 15.26, "LB_Specialist", (0, -0.14)),
    ("트뤼페르 (본머스)", 35, 14.76, "LB_Specialist", (-1.5, 0.14)),
    ("리브라멘토 (뉴캐슬)", 45, 14.88, "LB_Specialist", (0, 0.14)),
    ("브라운 (뮌헨)", 50, 14.80, "LB_Specialist", (0, -0.14)),
    ("카마라 (빌라)", 50, 16.12, "DM_PressCover", (0, 0.13)),
    ("사노 카이슈 (마인츠)", 40, 16.10, "DM_PressCover", (0, 0.13)),
    ("마누 코네 (로마)", 60, 15.70, "DM_PressCover", (-1.0, 0.13)),
    ("자이발트 (라이프치히)", 25, 15.66, "DM_PressCover", (-1.8, 0.14)),
    ("곤살루 하무스 (밀란)", 50, 15.24, "ST_PressTarget", (0, 0.13)),
    ("바이어 (도르트문트)", 35, 14.46, "ST_PressTarget", (-2.0, -0.13)),
    ("스트란드 라르센 (팰리스)", 40, 14.46, "ST_PressTarget", (3.0, -0.13)),
    ("패럿 (베티스)", 20, 14.52, "ST_PressTarget", (0, -0.14)),
    ("킨스키 (토트넘)", 18, 15.11, "GK_Sweeper", (-0.5, 0.13)),
    ("반데보르트 (라이프치히)", 15, 14.75, "GK_Sweeper", (1.2, 0.13)),
    ("페르브뤼헌 (브라이튼)", 40, 14.59, "GK_Sweeper", (3.8, 0.08)),
]
role_style = {
    "LB_Specialist": (C_RED, "s", "1순위: 전문 레프트백 (LB)"),
    "DM_PressCover": (C_BLUE, "^", "2순위: 압박형 #6/#8 커버 (DM)"),
    "ST_PressTarget": (C_AMBER, "D", "3순위: 공중전·압박 #9 백업 (ST)"),
    "GK_Sweeper": (C_TEAL, "o", "보조: 스위퍼 키퍼 벤치마크 (GK)"),
}
plotted_roles = set()
for nm, tm_m, fit, role, (dx, dy) in targets_vis:
    col, mk, lbl = role_style[role]
    ax2.scatter(tm_m, fit, s=135, color=col, marker=mk, alpha=0.88, edgecolors="#0F172A", lw=0.8,
                label=lbl if role not in plotted_roles else None, zorder=4)
    plotted_roles.add(role)
    ax2.text(tm_m + dx, fit + dy, f"{nm}\n({tm_m}M유로)", ha="center", va="center", fontsize=7.9, fontweight="bold", color="#0F172A")

ax2.axvspan(14, 42, color=C_TEAL, alpha=0.07, zorder=0)
ax2.text(24.5, 16.34, "현실적 영입 가능 가격대 (15M~42M 유로)", ha="center", va="top",
         fontsize=8.6, fontweight="bold", color=C_TEAL, bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=C_TEAL))
ax2.set_xlabel("Transfermarkt 2026년 11월 시장가치 (백만 유로)", fontsize=10.2, fontweight="bold")
ax2.set_ylabel("포체티노·토니 히메네스 전술 적합도 점수 (20점 만점)", fontsize=10.2, fontweight="bold")
ax2.set_xlim(11, 66)
ax2.set_ylim(14.18, 16.45)
ax2.grid(ls=":", alpha=0.7)
ax2.legend(loc="lower right", frameon=True, facecolor="white", framealpha=0.94, fontsize=8.4)
ax2.set_title("② 2027년 1월·여름 포체티노 전술 맞춤 영입 후보 (26세 이하 · 빅4 제외)\nLB 미첼(25M)·트뤼페르(35M) | DM 자이발트(25M)·사노(40M) | ST 바이어(35M)",
              fontsize=10.8, fontweight="bold", pad=10, color=C_NAVY)

fig.suptitle("포체티노 전술 기준 현 스쿼드 점검 및 2027 이적시장 영입 후보",
             fontsize=15, fontweight="bold", y=0.95, color=C_NAVY)
fig.text(0.96, 0.015, "Data: FM27 Scouting Attributes (Cross-Check) × Transfermarkt Nov 2026 Market Values | 현 주전 람멘스(전진 커버 성향 10)는 토니 히메네스 코치의 스위퍼 적응 훈련 우선",
         ha="right", fontsize=8.1, color="#64748B")
fig.savefig(os.path.join(FIG_DIR, "fig6_coaching_culture_and_2027_targets.png"), dpi=260)
plt.close(fig)

print("POLISHED ALL 6 CHARTS CLEANLY!")
