import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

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


C_RED = "#C8102E"
C_NAVY = "#1E293B"
C_TEAL = "#0D9488"
C_AMBER = "#D97706"
C_BLUE = "#2563EB"
C_PURPLE = "#7C3AED"

# =========================================================================
# FIG 7: 10,000x Monte Carlo Bubble Audit & Remaining 24-Game Relegation Sim
# =========================================================================
hist_npz = np.load(os.path.join(OUT, "mc_hist_dists.npz"))
proj_npz = np.load(os.path.join(OUT, "mc_season_proj.npz"))
df_sc = pd.read_csv(os.path.join(OUT, "mc_season_scenarios.csv"))

fig = plt.figure(figsize=(15.8, 7.6))
gs = fig.add_gridspec(2, 2, width_ratios=[1.05, 1.30], hspace=0.40, wspace=0.42, top=0.84, bottom=0.11, left=0.06, right=0.96)

# Left-Top: Carrick 25/26 (17G) 10,000x xPts Distribution
ax1 = fig.add_subplot(gs[0, 0])
c25 = hist_npz["carrick25"]
bins_c25 = np.arange(10, 44, 1) - 0.5
ax1.hist(c25, bins=bins_c25, density=True, color=C_AMBER, alpha=0.52, edgecolor="white", lw=0.6)
ax1.axvline(c25.mean(), color=C_NAVY, lw=2.0, ls="--", label=f"기대 승점 평균: {c25.mean():.1f}점")
ax1.axvline(39, color=C_RED, lw=2.6, label="실제 획득 승점: 39점 (+12.8점)")
ax1.axvspan(38.5, 43.5, color=C_RED, alpha=0.14)
ax1.annotate("상위 0.52% (192번 중 1번)\n기대치 대비 극단적 초과 성과\n90% 신뢰구간 [18, 34점]",
             xy=(39, 0.042), xytext=(29.2, 0.070), ha="center", fontsize=8.4, fontweight="bold", color="#991B1B",
             bbox=dict(boxstyle="round,pad=0.25", fc="#FEF2F2", ec=C_RED, lw=1.0),
             arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.2))
ax1.set_xlim(11, 43)
ax1.set_ylim(0, 0.115)
ax1.set_ylabel("확률 밀도", fontsize=9.8, fontweight="bold")
ax1.set_xlabel("캐릭 25/26 17경기 시뮬레이션 승점", fontsize=9.5, fontweight="bold")
ax1.grid(axis="y", ls=":", alpha=0.7)
ax1.legend(loc="upper left", frameon=True, facecolor="white", fontsize=8.3)
ax1.set_title("① 캐릭 25/26 17경기 승점 검증 (10,000회 포아송 시뮬레이션)", fontsize=10.8, fontweight="bold", color=C_NAVY, pad=6)

# Left-Bottom: Man Utd 26/27 (14G) 10,000x xPts Distribution
ax2 = fig.add_subplot(gs[1, 0])
m26 = hist_npz["mu26"]
bins_m26 = np.arange(4, 33, 1) - 0.5
ax2.hist(m26, bins=bins_m26, density=True, color=C_BLUE, alpha=0.50, edgecolor="white", lw=0.6)
ax2.axvline(m26.mean(), color=C_NAVY, lw=2.0, ls="--", label=f"기대 승점 평균: {m26.mean():.1f}점")
ax2.axvline(11, color=C_RED, lw=2.6, label="실제 승점: 11점 (-6.6점 · 19위)")
ax2.axvspan(3.5, 11.5, color=C_RED, alpha=0.14)
ax2.annotate("하위 8.57% 불운 구간\n(90% 신뢰구간 [10, 25점])\n기대 승점 기준 12~14위권",
             xy=(11, 0.048), xytext=(22.8, 0.072), ha="center", fontsize=8.4, fontweight="bold", color="#1E3A8A",
             bbox=dict(boxstyle="round,pad=0.25", fc="#EFF6FF", ec=C_BLUE, lw=1.0),
             arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.2))
ax2.set_xlim(4, 32)
ax2.set_ylim(0, 0.118)
ax2.set_ylabel("확률 밀도", fontsize=9.8, fontweight="bold")
ax2.set_xlabel("맨유 26/27 14경기 시뮬레이션 승점", fontsize=9.5, fontweight="bold")
ax2.grid(axis="y", ls=":", alpha=0.7)
ax2.legend(loc="upper right", frameon=True, facecolor="white", fontsize=8.3)
ax2.set_title("② 26/27 초반 14경기 승점 검증 (10,000회 포아송 시뮬레이션)", fontsize=10.8, fontweight="bold", color=C_NAVY, pad=6)

# Right (spanning both rows): Remaining 24-Match 20-Team Full EPL Simulation (4 Scenarios)
ax3 = fig.add_subplot(gs[:, 1])
sc_meta = [
    ("D_Injury_Cascade_NoFix", "D. 부상 악화·무보강\n(xG 1.55 / xGA 2.05)", proj_npz["pts_D"], "#991B1B"),
    ("A_StatusQuo_GW1_14_Rate", "A. 현 1~14R 페이스\n(xG 1.70 / xGA 1.85)", proj_npz["pts_A"], C_AMBER),
    ("B_Poch_11v11_Stabilized", "B. 포체티노 11v11 안정화\n(xG 1.90 / xGA 1.72)", proj_npz["pts_B"], C_BLUE),
    ("C_Poch_Plus_Jan_LB_DM_Fix", "C. 포체티노+1월 LB·DM\n(xG 1.95 / xGA 1.42)", proj_npz["pts_C"], C_TEAL),
]

y_pos = np.arange(len(sc_meta))
ax3.axvspan(20, 38.5, color=C_RED, alpha=0.07, zorder=0)
ax3.axvline(38.5, color=C_RED, ls="--", lw=1.3, zorder=1)
ax3.text(38.0, 3.42, "← 강등 위험선 (~38~39점)", ha="right", va="top", fontsize=8.6, fontweight="bold", color=C_RED)

for i, (key, lbl, arr, col) in enumerate(sc_meta):
    row = df_sc[df_sc["scenario"]==key].iloc[0]
    p10, p25, p50, p75, p90 = np.percentile(arr, [10, 25, 50, 75, 90])
    # 80% CI thin bar + IQR thick bar + median marker
    ax3.hlines(i, p10, p90, color=col, lw=3.2, alpha=0.50, zorder=3)
    ax3.hlines(i, p25, p75, color=col, lw=10.5, alpha=0.90, zorder=4)
    ax3.scatter([p50], [i], s=110, color="white", edgecolor=col, lw=2.5, zorder=5)
    # Right side probability badge
    badge = (f"평균 {row['final_pts_mean']:.1f}점 (중앙 {int(row['median_rank'])}위)\n"
             f"강등확률 {row['p_relegated_18_20']:.1f}% | Top10 {row['p_top10_1_10']:.1f}%")
    ax3.text(p90 + 1.2, i, badge, va="center", ha="left", fontsize=8.7, fontweight="bold", color=col,
             bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=col, lw=0.9, alpha=0.95))

ax3.set_yticks(y_pos)
ax3.set_yticklabels([m[1] for m in sc_meta], fontsize=9.2, fontweight="bold")
ax3.set_xlim(23, 81)
ax3.set_ylim(-0.55, 3.55)
ax3.set_xlabel("2026/27 시즌 최종 예상 승점 (굵은 막대=IQR 25~75%, 가는 선=80% 신뢰구간)", fontsize=10, fontweight="bold")
ax3.grid(axis="x", ls=":", alpha=0.7)
ax3.set_title("③ 잔여 24경기 EPL 전 구단(240경기) 10,000회 시뮬레이션\n1월 LB·DM 보강으로 기대실점을 0.43 줄이면 강등 확률 33.7% → 3.0% 감소",
              fontsize=11.0, fontweight="bold", color=C_NAVY, pad=10)

fig.suptitle("10,000회 시뮬레이션 검증: 25/26 3위 성적의 행운 비중과 26/27 잔여 시즌 강등 확률",
             fontsize=15, fontweight="bold", y=0.95, color=C_NAVY)
fig.text(0.96, 0.015, "Method: Empirical-Bayes shrunk 20-team Opta xG/xGA Poisson Engine (Home Advantage 1.143x, 240 remaining FPL fixtures, 10,000 runs) | KU-SDA 분석",
         ha="right", fontsize=8.1, color="#64748B")
fig.savefig(os.path.join(FIG, "fig7_monte_carlo_relegation_and_bubble.png"), dpi=260)
plt.close(fig)

# =========================================================================
# FIG 8: On/Off xGA/90 Forensics (LB & Pivot) + Game-State Sub Bootstrap
# =========================================================================
df_onoff = pd.read_csv(os.path.join(OUT, "onoff_xga90_11v11.csv")).sort_values("delta_xga90", ascending=True)
df_gs = pd.read_csv(os.path.join(OUT, "gamestate_subs_summary.csv"))

PLAYER_KR = {
    "Martinez": "마르티네스 (주로 CB)", "Shaw": "루크 쇼 (전문 LB)", "Dorgu": "도르구",
    "Tielemans": "틸레만스", "Maguire": "매과이어", "Mount": "마운트", "Baleba": "발레바",
    "Mainoo": "마이누", "Dalot": "달로트", "Andrey Santos": "안드레이 산토스",
    "Heaven": "헤븐 (19세)", "Mazraoui": "마즈라위", "Yoro": "요로 (20세)",
}

fig = plt.figure(figsize=(15.8, 7.6))
gs = fig.add_gridspec(2, 2, width_ratios=[1.10, 1.15], height_ratios=[1.35, 1.0], hspace=0.42, wspace=0.38, top=0.84, bottom=0.11, left=0.11, right=0.96)

# Left (spanning rows): Individual Player On vs Off xGA/90 Delta (11v11, excl. Anfield red)
ax1 = fig.add_subplot(gs[:, 0])
y_p = np.arange(len(df_onoff))
cols_p = [C_TEAL if v < -0.2 else (C_RED if v > 0.2 else "#64748B") for v in df_onoff["delta_xga90"]]
ax1.barh(y_p, df_onoff["delta_xga90"], color=cols_p, height=0.66, alpha=0.88, edgecolor="#0F172A", lw=0.6)
ax1.axvline(0, color="#0F172A", lw=1.1)
ax1.set_yticks(y_p)
ax1.set_yticklabels([f"{PLAYER_KR.get(r['player'], r['player'])} ({int(r['on_min'])}분)" for _, r in df_onoff.iterrows()], fontsize=9.0, fontweight="bold")
for k, (_, r) in enumerate(df_onoff.iterrows()):
    v = r["delta_xga90"]
    lbl = f"{v:+.2f}  (On {r['on_xga90']:.2f} vs Off {r['off_xga90']:.2f})"
    ax1.text(v + (0.04 if v >= 0 else -0.04), k, lbl, va="center", ha="left" if v >= 0 else "right", fontsize=8.0, fontweight="bold")
ax1.set_xlim(-1.65, 2.15)
ax1.set_xlabel("투입(On) vs 미투입(Off) 90분당 허용 기대실점 차이 (ΔxGA/90, 음수=수비 안정)", fontsize=9.8, fontweight="bold")
ax1.grid(axis="x", ls=":", alpha=0.7)
ax1.set_title("① 선수별 출전 유무(On/Off) 기대실점 차이 (13G · 안필드 8' 퇴장 제외)\n쇼(-0.66)·마르티네스(-0.75) 출전 시 안정 ↔ 요로(+1.16)·헤븐(+0.43) 상승",
              fontsize=10.6, fontweight="bold", color=C_NAVY, pad=10)

# Right-Top: Starting LB & Pivot Combination Audit (xGA vs xGD)
ax2 = fig.add_subplot(gs[0, 1])
combo_lbls = [
    "LB: 루크 쇼 (7G)", "LB: 달로트 역발 (4G)", "LB: 마르티네스 임시 (2G)",
    "중원: 산토스+틸레만스 (2G)", "중원: 마이누+틸레만스 (9G)", "중원: 발레바+산토스 (3G)"
]
combo_xga = [1.50, 2.36, 3.39, 1.10, 2.12, 2.19]
combo_xgd = [0.46, -0.64, -1.84, 0.93, -0.19, -1.07]
y_c = np.arange(len(combo_lbls))
w = 0.36
ax2.barh(y_c - w/2, combo_xga, height=w, color=[C_TEAL, C_AMBER, C_RED, C_TEAL, C_AMBER, C_RED], alpha=0.85, label="허용 xGA/경기")
ax2.barh(y_c + w/2, combo_xgd, height=w, color=C_NAVY, alpha=0.75, label="순 기대득실 xGD/경기")
ax2.axvline(0, color="#0F172A", lw=1.0)
ax2.axhline(2.5, color="#94A3B8", ls="--", lw=1.2)
for k in range(len(combo_lbls)):
    ax2.text(combo_xga[k] + 0.08, k - w/2, f"xGA {combo_xga[k]:.2f}", va="center", ha="left", fontsize=8.0, fontweight="bold")
    v = combo_xgd[k]
    ax2.text(v + (0.08 if v >= 0 else -0.08), k + w/2, f"{v:+.2f}", va="center", ha="left" if v >= 0 else "right", fontsize=8.0, fontweight="bold", color=C_NAVY)
ax2.set_yticks(y_c)
ax2.set_yticklabels(combo_lbls, fontsize=8.8, fontweight="bold")
ax2.set_xlim(-2.45, 4.80)
ax2.invert_yaxis()
ax2.grid(axis="x", ls=":", alpha=0.7)
ax2.legend(loc="lower right", frameon=True, facecolor="white", fontsize=8.0)
ax2.set_title("② 선발 레프트백·중원 조합별 기대득실 (26/27 EPL 14G)\n쇼 LB(+0.46)·산토스+틸레만스(+0.93)만 플러스 — 임시 LB 기용 시 급락",
              fontsize=10.5, fontweight="bold", color=C_NAVY, pad=8)

# Right-Bottom: Game-State-Controlled Substitution Impact (Bootstrap 95% CI)
ax3 = fig.add_subplot(gs[1, 1])
sub_plot = [
    ("아모림 25/26 · 열세(18)", 1.22, 0.00, 2.56, "p=0.061", C_BLUE),
    ("아모림 25/26 · 동점/리드(44)", -0.86, -1.66, -0.05, "p=0.041*", C_RED),
    ("캐릭 25/26 · 동점/리드(40)", 0.62, -0.38, 1.62, "p=0.232", C_AMBER),
    ("캐릭 26/27 · 열세(16)", 1.50, 0.31, 2.69, "p=0.013*", C_TEAL),
    ("캐릭 26/27 · 동점/리드(12)", -0.92, -2.42, 0.75, "p=0.276", C_RED),
    ("포체티노 26/27 · 전체(15)", 0.60, -0.87, 1.93, "p=0.409", C_PURPLE),
]
ys = np.arange(len(sub_plot))
ax3.axvline(0, color="#0F172A", lw=1.1, ls="--")
for k, (lbl, est, lo, hi, pv, col) in enumerate(sub_plot):
    ax3.hlines(k, lo, hi, color=col, lw=2.8, alpha=0.75)
    ax3.scatter([est], [k], s=85, color=col, edgecolor="#0F172A", lw=0.7, zorder=4)
    ax3.text(hi + 0.12, k, f"{est:+.2f} ({pv})", va="center", ha="left", fontsize=8.2, fontweight="bold", color=col)
ax3.set_yticks(ys)
ax3.set_yticklabels([x[0] for x in sub_plot], fontsize=8.6, fontweight="bold")
ax3.set_xlim(-2.8, 4.1)
ax3.invert_yaxis()
ax3.set_xlabel("교체 직전 15분 대비 직후 15분 순 슈팅 변화 (ΔNet Shots, 95% 신뢰구간)", fontsize=9.2, fontweight="bold")
ax3.grid(axis="x", ls=":", alpha=0.7)
ax3.set_title("③ 경기 상황별 교체 전후 15분 슈팅 변화 (52G · 10,000회 부트스트랩)\n캐릭 26/27 열세 교체(+1.50, p=0.013)는 효과 있었으나 동점·리드 교체(-0.92)가 역효과",
              fontsize=10.3, fontweight="bold", color=C_NAVY, pad=8)

fig.suptitle("선수·조합별 출전 유무(On/Off) 수비 지표와 경기 상황별 교체 효과 검증",
             fontsize=15, fontweight="bold", y=0.95, color=C_NAVY)
fig.text(0.96, 0.015, "Data: Official FPL Opta (476 player-match logs) & ESPN 52-Match EPL Play-by-Play (Non-injury subs, Paired Bootstrap 10,000x) | *p < 0.05",
         ha="right", fontsize=8.1, color="#64748B")
fig.savefig(os.path.join(FIG, "fig8_onoff_xga_and_gamestate_subs.png"), dpi=260)
plt.close(fig)

print("GENERATED FIG 7 AND FIG 8 CLEANLY!")
