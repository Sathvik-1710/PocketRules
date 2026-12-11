# Pocket Rules Weekly Report (MOCK)

> Generated: 2026-11-28T11:53:35.984980+05:30 IST (`2026-11-28T06:23:35.984980+00:00` UTC) | Schema v1.0
> **NOTICE: n < 50 videos: directional only** (comparable n = 5, excluded too-new = 1)

## 1. Per-Episode Platform Summary

| Episode | Title | Status | YT Views | YT Avg% | YT Shares/View | IG Views | IG Shares/View | IG Skip% | FB Plays | Retention (1s / 3s / End / Drop) |
|---|---|---|---|---|---|---|---|---|---|---|
| `ep01_jam_trap` | The 24-Option Choice Trap | Comparable | 1800 | 61.5% | 3.00% | 4200 | 2.00% | 36.0% | disabled/missing | 94% / 84% / 42% / -18.0%@18.0s |
| `ep02_cookie_reciprocity` | The Free Cookie Trap | Comparable | 1200 | 54.0% | 1.50% | missing | N/A | N/A | disabled/missing | 90% / 78% / 36% / -21.0%@14.0s |
| `ep03_viral_outlier` | Why 99 Cents Tricks You | Comparable | 120000 | 74.2% | 4.00% | 18500 | 3.00% | 28.0% | disabled/missing | 96% / 89% / 51% / -11.0%@22.0s |
| `ep04_hook_leak_tie` | The Anchoring Price Lie | Comparable | 1200 | 41.0% | 1.50% | missing | N/A | N/A | disabled/missing | 72% / 52% / 21% / -28.0%@3.0s **HOOK LEAK** |
| `ep05_zero_views_edge` | Zero View Safe Edge | Comparable | 0 | 0.0% | N/A | missing | N/A | N/A | disabled/missing | N/A |
| `ep06_too_new` | Just Posted (<48h) | TOO NEW (<48h) | too_new | N/A | N/A | missing | N/A | N/A | disabled/missing | N/A |

### Videos Flagged `too new` (< 48h — excluded from comparisons)
- `ep06_too_new` (Just Posted (<48h)) — posted 2026-11-28T10:00:00+05:30

## 2. Top & Bottom 3 Comparable Episodes

### By Shares per View
- **Top 3:** `ep03_viral_outlier` (4.00%); `ep01_jam_trap` (3.00%); `ep02_cookie_reciprocity` (1.50%)
- **Bottom 3:** `ep02_cookie_reciprocity` (1.50%); `ep04_hook_leak_tie` (1.50%); `ep01_jam_trap` (3.00%)

### By Average Percentage Viewed (YouTube)
- **Top 3:** `ep03_viral_outlier` (74.2%); `ep01_jam_trap` (61.5%); `ep02_cookie_reciprocity` (54.0%)
- **Bottom 3:** `ep05_zero_views_edge` (0.0%); `ep04_hook_leak_tie` (41.0%); `ep02_cookie_reciprocity` (54.0%)

## 3. Performance by Variable (Mean & Median side-by-side)

| Variable | Value | n | Views (Mean / Median) | YT Avg% (Mean / Median) | Shares/View (Mean / Median) |
|---|---|---|---|---|---|
| `format` | E | n=2 | 60900 / 60900 | 67.8% / 67.8% | 3.50% / 3.50% |
| `format` | A | n=1 | 0 / 0 | 0.0% / 0.0% | N/A / N/A |
| `format` | B | n=1 | 1200 / 1200 | 41.0% / 41.0% | 1.50% / 1.50% |
| `format` | D | n=1 | 1200 / 1200 | 54.0% / 54.0% | 1.50% / 1.50% |
| `hook_type` | question | n=2 | 60900 / 60900 | 67.8% / 67.8% | 3.50% / 3.50% |
| `hook_type` | bold claim | n=1 | 1200 / 1200 | 41.0% / 41.0% | 1.50% / 1.50% |
| `hook_type` | mini story | n=1 | 0 / 0 | 0.0% / 0.0% | N/A / N/A |
| `hook_type` | shock fact | n=1 | 1200 / 1200 | 54.0% / 54.0% | 1.50% / 1.50% |
| `setting` | office | n=2 | 60600 / 60600 | 57.6% / 57.6% | 2.75% / 2.75% |
| `setting` | supermarket | n=2 | 1500 / 1500 | 57.8% / 57.8% | 2.25% / 2.25% |
| `setting` | bank | n=1 | 0 / 0 | 0.0% / 0.0% | N/A / N/A |
| `pacing` | fast | n=2 | 600 / 600 | 27.0% / 27.0% | 1.50% / 1.50% |
| `pacing` | slow-then-fast | n=2 | 60900 / 60900 | 67.8% / 67.8% | 3.50% / 3.50% |
| `pacing` | medium | n=1 | 1200 / 1200 | 41.0% / 41.0% | 1.50% / 1.50% |
| `outro` | FOLLOW FOR THE NEXT RULE | n=2 | 600 / 600 | 27.0% / 27.0% | 1.50% / 1.50% |
| `outro` | WATCH HOW THIS PLAYS OUT | n=2 | 60900 / 60900 | 67.8% / 67.8% | 3.50% / 3.50% |
| `outro` | SAVE THIS FOR LATER | n=1 | 1200 / 1200 | 41.0% / 41.0% | 1.50% / 1.50% |

## 4. Competitor Outliers Reference
- Source: `competitor_outliers.md` (1 outliers >= 2.0x)
  - | 3.50x | Zach D. Films | The $24 Jam Trap That Stumped Experts | 37 | 2026-11-16 (Mon) |

## 5. Candidate Learnings (Status: `proposed` — human approval required)
1. **[low | n=5 | status=proposed]** Episodes trailing channel 3s retention median have weaker Frame-0 visual/line hooks.
   - Evidence: 1/5 comparable episodes flagged hook_leak (ep04_hook_leak_tie).
   - Proposed change: Review first-3s hook framing on next single script (do not batch-edit existing queue).
2. **[low | n=5 | status=proposed]** Testing format='E' outperforms 'A' on median views (60900 vs 0).
   - Evidence: format 'E' (n=2, median_views=60900) vs 'A' (n=1, median_views=0).
   - Proposed change: One-variable test: prioritize format='E' in next batch (Rosh approves in SYNC.md).
3. **[low | n=5 | status=proposed]** Testing hook_type='question' outperforms 'mini story' on median views (60900 vs 0).
   - Evidence: hook_type 'question' (n=2, median_views=60900) vs 'mini story' (n=1, median_views=0).
   - Proposed change: One-variable test: prioritize hook_type='question' in next batch (Rosh approves in SYNC.md).
4. **[low | n=5 | status=proposed]** Testing setting='office' outperforms 'bank' on median views (60600 vs 0).
   - Evidence: setting 'office' (n=2, median_views=60600) vs 'bank' (n=1, median_views=0).
   - Proposed change: One-variable test: prioritize setting='office' in next batch (Rosh approves in SYNC.md).
5. **[low | n=5 | status=proposed]** Testing pacing='slow-then-fast' outperforms 'fast' on median views (60900 vs 600).
   - Evidence: pacing 'slow-then-fast' (n=2, median_views=60900) vs 'fast' (n=2, median_views=600).
   - Proposed change: One-variable test: prioritize pacing='slow-then-fast' in next batch (Rosh approves in SYNC.md).
6. **[low | n=5 | status=proposed]** Testing outro='WATCH HOW THIS PLAYS OUT' outperforms 'FOLLOW FOR THE NEXT RULE' on median views (60900 vs 600).
   - Evidence: outro 'WATCH HOW THIS PLAYS OUT' (n=2, median_views=60900) vs 'FOLLOW FOR THE NEXT RULE' (n=2, median_views=600).
   - Proposed change: One-variable test: prioritize outro='WATCH HOW THIS PLAYS OUT' in next batch (Rosh approves in SYNC.md).
