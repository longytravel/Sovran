Verdict: NOT HAPPY

**Blockers:**
1. **Exclusions (`review/CHOOSER-DECISION.md` Rows 1, 13):** No. Fixed in `DESIGN.md` (§7.1, §7.7, Appendix B) only; `review/CHOOSER-DECISION.md` was not supplied to the merger and remains unedited.
2. **Winner rule (`DESIGN.md` §7.6) / `review/CHOOSER-DECISION.md` Rows 3–7:** No (`DESIGN.md` §7.6: Yes; `review/CHOOSER-DECISION.md` Rows 3–7: No — unedited, still contradict `DESIGN.md` §7.6–§7.7).
3. **Post-freeze swap (`DESIGN.md` Ch. 12, Step 1.6):** Yes.
4. **Rule 5/`P` switch (`DESIGN.md` §0.4, §7.1):** Yes.

**New contradictions from edits:** None in `DESIGN.md`.

**Exact remaining text (`review/CHOOSER-DECISION.md`):**
- **Row 1:** Col 1: `**Do not use Optuna's checked history-dependent paths or history-refitting GP surrogates** (GPSampler, BoTorchSampler; HEBO unmeasured; Ax unsupported)`. Col 3: replace `bandits #29…` with `scaling: 4.4 blog (GPSampler/BoTorchSampler O(N³)), SUPPORTED, C. optimisers #30 (HEBO unmeasured, PARTLY, C), #38 (Ax O(n³) NOT SUPPORTED, C).`
- **Rows 3–7:** Row 5 Col 1: `**Idea-layer challenger G:** greedy (10% and 0% floors, like T,U,C)`. Row 6 Col 3: replace CMA-MAE clause with `Rank weighting is our heuristic; CMA-MAE (continuous, QD #19) did not isolate parent weighting.` Rows 3–7 Col 4: `16-config factorial (§7.6): Qualify→Leader (highest median; retain within 5% or paired-test indistinguishable)→Cost (lowest median deep p99 across seeds 1–3; ties: T,U,G,C; card>parzen; 10%>0%).`
- **Row 13:** Add `BOHB` to Col 1; append to Col 3: `bandits #29: BO+Hyperband, PARTLY, A (cheap fidelity: bandits #27; growth unsourced: optimisers #43 NOT SUPPORTED, bandits #31 NO SOURCE).`
