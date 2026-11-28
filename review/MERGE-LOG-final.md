| # | Reviewer | Blocker | Where applied |
|---|---|---|---|
| 1 | ASTRA | Pick lag must hold when epochs are short: "Two intervening epochs contain at most 500 issued picks." | DESIGN §0.7 (pick-lag row) |
| 2 | ASTRA | Chooser and write costs must be charged per issued epoch; "250-test epochs" becomes "epochs of up to 250 tests" | DESIGN Ch. 4 (choose, write and "never happens" rows). Decision table Row 2 wording, for consistency |
| 3 | ASTRA | Exploration floor reserves every tenth issued pick and carries the count across epoch boundaries | DESIGN §7.1 (Level 1 and Level 1b headings, Level 1b text) |
| 4 | NEON | Decision table Row 1: new column 1 text; the bandits #29 clause replaced with the 4.4 blog, HEBO and Ax evidence | Decision table Row 1 |
| 5 | NEON | Rows 3–7: new column 1 for G; Row 6 CMA-MAE clause replaced; column 4 replaced by the 16-configuration factorial decision rule | Decision table Rows 3–7 |
| 6 | NEON | Row 13: BOHB added to the parked list, with its evidence | Decision table Row 13 |
| 7 | FABLE (Blocker 1) | Pass line 5: near-copy share under 5%; R's share is reported, not gated | DESIGN §7.6 pass line 5. Decision table Row 9, for consistency |
| 8 | FABLE (Blocker 1) | Pass line 6: baseline moves to 10⁶; the 10⁴ reading is reported, not gated | DESIGN §7.6 pass line 6; Ch. 4 chooser row; step 1.5a |
| 9 | FABLE (Blocker 1) | Landscape tuned on calibration seeds 101–105, before the pre-registration hash, until R's median planted share is 15–40% | DESIGN §7.6 "The landscape"; step 1.5a |
| 10 | FABLE (Blocker 2) | Free-count index budgeted: a 64 MB fixed page cache; ~24 B a test on disk; under 5 µs a pick | DESIGN §0.4, §0.5, §5.1, §5.3, §5.4, §7.6 predictions, Ch. 4, §11.1, §11.3, step 1.2 |
