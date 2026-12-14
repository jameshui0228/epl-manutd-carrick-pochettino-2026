# 강등 확률 33.7%, 부상 겹치면 61.4% — 맨유는 어쩌다 진짜 강등 후보가 됐나

**한국어** | [English](README.md) · [후속 2편 보기 (12/14 팰리스전 패배·포체티노 경질 판정)](https://github.com/jameshui0228/epl-manutd-pochettino-verdict-2026)

> **캐릭의 3위 거품(상위 0.52%), 155M 파운드 여름 이적시장의 구멍, 90분 경기별 붕괴 패턴과 10,000회 시뮬레이션으로 따져본 올드 트래포드의 책임 소재** — 2025/26–2026/27 맨체스터 유나이티드 **57경기 90분 경기별 기록(EPL 52경기 + UCL 5경기)**, 공식 프리미어리그 Opta 선수별 기록 **476행**, 구·신 **코치진 12명 실제 인터뷰·훈련 방식 비교**, 그리고 **10,000회 포아송 시뮬레이션 · 출전 유무(On/Off) 수비 지표 · 경기 상황별 교체 효과 검증**을 결합한 축구 데이터 분석 프로젝트입니다.

- **KU-SDA 매거진 원고 (Markdown)**: [ku_sda_manutd_carrick_pochettino_2026.md](ku_sda_manutd_carrick_pochettino_2026.md)
- **웹 매거진 레이아웃 (HTML)**: [ku_sda_manutd_carrick_pochettino_2026.html](ku_sda_manutd_carrick_pochettino_2026.html)
- **인쇄용 매거진 PDF (13p)**: [ku_sda_manutd_carrick_pochettino_2026.pdf](ku_sda_manutd_carrick_pochettino_2026.pdf)

---

## 핵심 분석 결과 (`2026년 12월 8일` EPL 14R 종료 기준)

1. **캐릭 25/26 3위 성적(승점 39점)은 10,000회 시뮬레이션 기준 상위 `0.52%`(192번 중 1번)의 초과 성과**
   - 당시 17경기 기대 승점은 **`26.20점`**(`90% CI [18, 34점]`)으로, 실제 승점이 기대치보다 `+12.80점`(`+9.63골`) 높았습니다.
   - 반대로 현재 19위(승점 11점)는 기대 승점 **`17.63점`** 대비 **하위 `8.57%` 불운 구간**입니다(공격 `xG` 리그 5위 · 결정력 18위 `-6.70` · 기대실점 19위 `27.80` · 지난 시즌 대비 `BPS/90` 하락 폭 하위 7명 전원 수비수).
2. **잔여 24경기 EPL 전 구단(240경기) 10,000회 시뮬레이션**
   - 현 1~14R 페이스 유지 시 예상 최종 승점 `41.8점`(**강등 확률 `33.69%`**), 부상 악화 시 **`61.36%`**.
   - 포체티노 11대11 경기력 안정화 시 강등 확률 **`13.13%`**, **1월 전문 레프트백·압박형 수비형 미드필더 보강(`xGA 1.42`) 시 `3.04%`**(예상 `51.5점`, Top 10 진입 확률 `47.8%`)로 감소.
3. **선수·조합별 출전 유무(On/Off) 수비 지표로 본 레프트백·중원 공백**
   - **루크 쇼가 전문 LB로 선발 출전한 7경기**는 `xGA 1.50 · xGD +0.46`(`On -0.66 xGA/90`)으로 상위권 수준이지만, **달로트 역발 LB(`xGA 2.36`) · 마르티네스 임시 LB(`xGA 3.39`)** 기용 시 즉시 무너졌습니다.
   - 중원은 **`산토스 + 틸레만스`(`xGA 1.10 · xGD +0.93`)**만 공수 균형을 맞췄습니다.
4. **경기 상황별 교체 효과 검증 (`52경기 146건` · `10,000회 부트스트랩`)**
   - 캐릭 26/27의 **열세 상황 교체(`16건`, 평균 `69.8분`)는 통계적으로 유의한 슈팅 반전(`ΔNet +1.50`, `p = 0.013`)**을 냈습니다. 진짜 약점은 **교체 시점이 늦었다는 점**과 **동점·리드 시 꺼낸 수비 교체(`ΔNet -0.92`)의 역효과**였습니다.
5. **코치진 12명 교체와 수비 원칙 충돌**
   - 스티브 홀랜드·크레이그 모슨(미드블록·오프사이드 라인·라인 선방)에서 헤수스 페레스·미겔 다고스티노·토니 히메네스(주기화 훈련·2대2/4대4 압박·스위퍼 키퍼)로 바뀌면서 **“라인 유지”에서 “상대 침투 주자 끝까지 추적”으로 수비 원칙이 충돌**(13R 뉴캐슬전 루크 쇼 Sky Sports 인터뷰로 확인)했고, 뒷공간 역습·스루패스 실점 비중이 **`0% → 36.4%`**로 급증했습니다.

---

## 주요 시각화 (총 8종)

| FIG 01 · 최근 52경기 EPL 흐름 | FIG 07 · 10,000회 시뮬레이션 & 강등 확률 |
|---|---|
| ![FIG 01](outputs/fig1_regime_trajectory_57matches.png) | ![FIG 07](outputs/fig7_monte_carlo_relegation_and_bubble.png) |

| FIG 08 · 출전 유무(On/Off) 수비 & 교체 효과 | FIG 02 · 시간대별 기대실점 & 실점 유형 |
|---|---|
| ![FIG 08](outputs/fig8_onoff_xga_and_gamestate_subs.png) | ![FIG 02](outputs/fig2_telescoping_xga_and_subs.png) |

| FIG 03 · 크로스 vs 팀 태클 변화 | FIG 04 · 결정력 편차 & 수비 7인 하락 |
|---|---|
| ![FIG 03](outputs/fig3_tactical_dna_crosses_vs_press.png) | ![FIG 04](outputs/fig4_player_accountability_matrix.png) |

| FIG 05 · 경기당 득실차 원인 분해 | FIG 06 · 현 스쿼드 점검 & 2027 영입 후보 |
|---|---|
| ![FIG 05](outputs/fig5_root_cause_waterfall.png) | ![FIG 06](outputs/fig6_coaching_culture_and_2027_targets.png) |

---

## 바로 확인 및 재현하기

```bash
python3 portfolio_demo.py
pip install -r requirements.txt
python3 scripts/reproduce_all_charts.py
```

- **출처 및 한계**: 프리미어리그 공식 FPL Opta API(`r = 0.9999` 검증), ESPN Public Soccer API(57경기 원문), Football-Data.co.uk, `xgmind`, 2026년 공식 인터뷰·현지 보도, Transfermarkt(2026년 11월). `FM27` 원천 DB·세이브 파일은 `.gitignore`로 제외했으며, 풀영상 트래킹·26/27 `(x, y)` 패스 네트워크·유료 페이월 전문은 포함하지 않습니다.
