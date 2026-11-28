| # | Reviewer | Blocker | Where applied |
|---|---|---|---|
| 1 | ASTRA | Winner rule: tied leaders were ambiguous, and the 10% cost band could pick a slower winner | §7.6 decision rule steps 2–3, replaced with the reviewer's text. The tie order matches NEON's requested order: T, U, G, C; card before `parzen`; 10% before 0% |
| 2 | ASTRA | Unused settings: cost was timed as CPU only, not as elapsed time per issued pick | §7.6 measure 5; §7.1 "Unused settings" cost bullet; Ch. 4 "Choose 1,000 settings" row |
| 3 | ASTRA | Allocation: a shorter epoch cannot meet a 5% cap when only one idea is eligible | §7.1 Epochs, Level 1 "Filling the slots" and idea-layer challengers; §7.6 shared settings. All now use a 12-pick cap per nominal 250-slot epoch, with the round carried across extra epochs |
| 4 | ASTRA | §0.6 wording for cost and memory | §0.6: the chooser bullet now says "Apply §7.6 pass lines 6–7 for cost and memory." |
| 5 | ASTRA | §7.5 wording for the 0% floor | §7.5 side panels, plus the matching "will not show" note |
| 6 | NEON | Exclusions in `review/CHOOSER-DECISION.md` Rows 1 and 13 | That file was not supplied, so it could not be edited here. DESIGN.md §7.1, §7.7 and Appendix B already carry the requested content (Optuna and GP exclusions, HEBO unmeasured, Ax unsupported, BOHB parked). DESIGN.md is unchanged for this blocker |
| 7 | NEON | `CHOOSER-DECISION.md` Rows 3–7 contradict §7.6–§7.7 | That file was not supplied, so it could not be edited here. DESIGN.md already matches the requested row text: G runs at both floors (§7.1); rank weighting is our heuristic (§7.7); the order is Qualify, then Leader, then Cost, with the tie order in §7.6 (blocker 1) |
| 8 | NEON | `parzen` cold-switch steps clash, which breaks parity when N is not a multiple of 256 | §7.1 "Rule switches", cold-switch steps 1–3 replaced by the reviewer's two steps |
