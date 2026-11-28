Verdict: NOT HAPPY

**Blockers:**
1. **Exclusions (`review/CHOOSER-DECISION.md` Rows 1, 13):** No. Fixed in `DESIGN.md` only.
2. **Winner rule (`DESIGN.md` §7.6):** Yes, but unedited `CHOOSER-DECISION.md` Rows 3–7 now contradict `DESIGN.md` §7.6–§7.7.
3. **Post-freeze swap (`DESIGN.md` Ch. 12, Step 1.6):** Yes.
4. **Rule 5/`P` switch (`DESIGN.md` §0.4, §7.1):** No (contradiction added). §0.4/warm fixed, but §7.1 cold-switch 1–3 clash: Step 2 builds elites/ring after Step 1 needs them; Step 3's commit rebuild overwrites Step 1's boundary replay when `N%256≠0`, breaking parity.

**Exact remaining text:**
- **`review/CHOOSER-DECISION.md`:**
  - **Row 1:** Col 1: `**Do not use Optuna or history-refitting GP surrogates** (GPSampler, BoTorchSampler; HEBO unmeasured; Ax unsupported)`. Col 3: replace `bandits #29…` with `scaling: 4.4 blog (GPSampler/BoTorchSampler O(N³)), SUPPORTED, C. optimisers #30 (HEBO unmeasured, PARTLY, C), #38 (Ax O(n³) NOT SUPPORTED).`
  - **Rows 3–7:** Row 5 col 1: `**Idea-layer challenger G:** greedy (10% and 0% floors, like T,U,C)`. Row 6 col 3: replace CMA-MAE clause with `Rank weighting is our heuristic; CMA-MAE did not isolate parent weighting.` Rows 3–7 col 4: `16-config factorial (§7.6): Qualify→Leader→Cost (ties: T,U,G,C; card>parzen; 10%>0%).`
  - **Row 13:** Add `BOHB`; append `bandits #29: BO+Hyperband (PARTLY, A; cheap fidelity, bandits #27, SUPPORTED, A; growth unsourced, optimisers #43, bandits #31).`
- **`DESIGN.md` §7.1 (`parzen` cold-switch 1–3):** `1. Per idea, scan rows 1..N serially (§6.4.4/§6.4.6; zero summary re-runs), updating 32 elites and 224-test ring. 2. At B=⌊N/256⌋×256, build study from elites+ring at B (empty if B=0; seed (life seed, idea, B/256)), then tell B+1..N before commit.`
