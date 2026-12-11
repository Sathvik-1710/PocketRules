# Pocket Rules Weekly Report (MOCK)

> Generated: 2026-12-07T18:18:02.687048+05:30 IST (`2026-12-07T12:48:02.687048+00:00` UTC) | Schema v1.0
> **Top KPIs:** `stayed_to_watch` median = **58.0%** | `us_avg_sec_per_view` median = **22.5s**
> **NOTICE: n < 50 videos: directional only** (comparable n = 2, excluded too-new = 1)

## 1. Per-Episode Platform Summary

| Episode | Title | Stayed to Watch | US Avg s/View | Status | YT Views | YT Avg% | YT Shares/View | IG Views | IG Skip% | FB Plays | Retention (1s / 3s / End / Drop) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `ep_full_3platforms` | The 24-Option Choice Trap | 58.0% | 22.5s | Comparable | 1240 | 56.2% | 2.74% | 4320 | 42.0% | disabled/missing | 94% / 81% / 38% / -20.0%@18.0s |
| `ep_yt_ig_only` | The Free Cookie Trap | 58.0% | 22.5s | Comparable | 1240 | 56.2% | 2.74% | 4320 | 42.0% | disabled/missing | 94% / 81% / 38% / -20.0%@15.3s |
| `ep_too_new` | Future Too-New Episode (<48h) | N/A | N/A | TOO NEW (<48h) | too_new | N/A | N/A | too_new | N/A | disabled/missing | N/A |

## 1b. 6-Metric Viral Territory Scorecard

| Episode | Overall | Viewed vs Swiped (`>=85%`) | Duration-Tiered APV | Like/View (`>=5%`) | Comments+Shares (`>=0.5%`) | First Failing Metric (1 Lever to Tune) |
|---|---|---|---|---|---|---|
| `ep_full_3platforms` | **RED** | RED (58.0%) | RED (56.2% / 40s+ >=80%) | GREEN (7.02%) | GREEN (3.71%) | Viewed vs. Swiped Away [RED: 58.0% vs >=85%] |
| `ep_yt_ig_only` | **RED** | RED (58.0%) | RED (56.2% / 20-40s >=90%) | GREEN (7.02%) | GREEN (3.71%) | Viewed vs. Swiped Away [RED: 58.0% vs >=85%] |

### Videos Flagged `too new` (< 48h — excluded from comparisons)
- `ep_too_new` (Future Too-New Episode (<48h)) — posted 2099-01-01T05:30:00+05:30

## 2. Top & Bottom 3 Comparable Episodes

### By Shares per View
- **Top 3:** `ep_full_3platforms` (2.74%); `ep_yt_ig_only` (2.74%)
- **Bottom 3:** `ep_full_3platforms` (2.74%); `ep_yt_ig_only` (2.74%)

### By Average Percentage Viewed (YouTube)
- **Top 3:** `ep_full_3platforms` (56.2%); `ep_yt_ig_only` (56.2%)
- **Bottom 3:** `ep_full_3platforms` (56.2%); `ep_yt_ig_only` (56.2%)

## 3. Performance by Variable (Mean & Median side-by-side)

| Variable | Value | n | Views (Mean / Median) | YT Avg% (Mean / Median) | Shares/View (Mean / Median) |
|---|---|---|---|---|---|
| `format` | D | n=1 | 1240 / 1240 | 56.2% / 56.2% | 2.74% / 2.74% |
| `format` | E | n=1 | 1240 / 1240 | 56.2% / 56.2% | 2.74% / 2.74% |
| `hook_type` | question | n=1 | 1240 / 1240 | 56.2% / 56.2% | 2.74% / 2.74% |
| `hook_type` | result_first | n=1 | 1240 / 1240 | 56.2% / 56.2% | 2.74% / 2.74% |
| `lighting_preset` | (unset) | n=2 | 1240 / 1240 | 56.2% / 56.2% | 2.74% / 2.74% |
| `setting` | bakery | n=1 | 1240 / 1240 | 56.2% / 56.2% | 2.74% / 2.74% |
| `setting` | supermarket | n=1 | 1240 / 1240 | 56.2% / 56.2% | 2.74% / 2.74% |
| `pacing` | fast | n=1 | 1240 / 1240 | 56.2% / 56.2% | 2.74% / 2.74% |
| `pacing` | slow-then-fast | n=1 | 1240 / 1240 | 56.2% / 56.2% | 2.74% / 2.74% |

## 4. Competitor Outliers Reference
- Source: `competitor_outliers.md` (1 outliers >= 2.0x)
  - | 3.50x | Zach D. Films | The $24 Jam Trap That Stumped Experts | 37 | 2026-11-16 (Mon) |

## 5. Candidate Learnings (Status: `proposed` — human approval required)
- _Not enough comparable data to propose variable changes (`n < 2`)._

## 6. Weekly Experiment Loop — Verify 1 & Verify 2 (YouTube + Meta Unified)

- **Experiment:** `exp_w1_baseline` (`week01`) — Week 1 Baseline (Dynamic 20-30s Brian Shorts)
- **Hypothesis:** Establish 7-day baseline across YT + Meta for 7-beat dynamic Shorts (q09-q15) with Brian narration and continuous stage.
- **Variable Changed:** `none (baseline)` | **Target Metric:** `youtube_avg_pct` (win threshold `>= 0.0%`)
- **Verdict (`BASELINE_COLLECTING`):** Baseline cohort collecting (0/7 valid 7d-matured episodes in A).

| Variant | Valid 7d n `[measured]` | YT Views Med | YT Avg% Med | YT Subs/1k Med | YT Viewed/Swiped% | IG Views Med | IG Skip% Med | IG Shares/View Med |
|---|---|---|---|---|---|---|---|---|
| (none) | 0 | N/A | N/A | N/A | not collected | N/A | N/A | N/A |

## 7. Monthly Projection Table (Low / Base / High) — Feb 1, 2027 YPP Rules

- **2027 YPP Gate:** `1,000` subs + (`8,000` valid watch hrs/365d OR `20,000,000` Shorts views/90d; `10,000,000`/90d ongoing Shorts pool).
- **Inputs `[measured]` (medians across n=2 comparable):** YT views/video=`1,240`, YT avg%=`56.2%`, Subs/1k=`18.55`, Duration=`37s`, IG views/reel=`4,320`.

| Scenario (`[estimated]` @ 30 Shorts/mo) | 30d YT Views | 90d YT Views (vs 20M / 10M) | 30d Subs Added | 90d Watch Hrs | 30d IG Views |
|---|---|---|---|---|---|
| Low (0.5x) | 18,600 | 55,800 (0.28% / 0.56%) | 345.0 | 322.3h | 64,800 |
| Base (1.0x) | 37,200 | 111,600 (0.56% / 1.12%) | 690.0 | 644.6h | 129,600 |
| High (2.0x) | 74,400 | 223,200 (1.12% / 2.23%) | 1380.0 | 1,289.2h | 259,200 |
