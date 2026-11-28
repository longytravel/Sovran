# CHOOSER-OPTIONS

**How to read this.**
- **[S]** means the fact-check marked the claim SUPPORTED.
- **[P]** means the fact-check marked it PARTLY true; the caveat is given next to it.
- Text with no tag is our own design reasoning and is **untested**.

**Evidence grades** (for "does it learn well"):
- **A** = peer-reviewed results with measurements. None of these are on trading.
- **B** = official documentation or vendor rules of thumb.
- **C** = a README, bug report or blog only.

## 1. The answer

**Yes, there is something more suitable than Optuna.**

**Optuna breaks our hard rule.**
- Optuna's own documentation says the work per pick for its default method (TPE) grows with the number of finished tests [S].
- Even Optuna's random picker re-collects all past trials on every pick [S].
- One user measured TPE slowing from about 60 ms to about 170 ms per pick within just 1,000 trials [S]. This is a single report, grade C.
- The evidence that Optuna fails our rule is solid.

**The better fit is a two-layer chooser.**
- **Top layer:** a "bandit" picks the idea. A bandit is a method that splits a budget between options using a few running numbers per option.
- **Bottom layer:** a small, fixed-size searcher tunes the settings inside that idea. This is either our "fixed card" or the Rust library `parzen` in its bounded mode.

**How strong the evidence is:**
- That these stay flat: moderate.
- That they learn well: only general-purpose. The papers are good, but none are on forex.
- Nobody has shown any of them beating random picking on a problem like ours. Section 6 is the test that decides it.

## 2. Ranked options

| # | Option | What it is | Flat as history grows? | Thousands of ideas? | Evidence it learns | Grade | Rust-ready? | Verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | **Discounted Thompson sampling** | Keeps a "best guess plus uncertainty" per idea. Draws a random plausible value for each idea and backs the highest. Old results fade. | Updates: yes, constant size [P]. Each pick touches every idea (10,000), not the history [P]. | Yes. New ideas start from a default guess. | A Gaussian discounted version has proven guarantees when conditions change [S]. | A (not our domain) | Partly. `trashpanda` v0.1.0 has it, but only for 0/1-style rewards and with no benchmarks [S]. Otherwise about 50 lines to hand-write. | **Idea layer** |
| 2 | **TS-UCB** | Thompson sampling plus an "optimism bonus" for under-tested options. | As option 1. The paper says the extra compute is negligible [P]. | Yes | Materially lower regret (lost score) than plain Thompson sampling, on synthetic and real data [S]. | A | Hand-write | **Test head-to-head with option 1** |
| 3 | **Hierarchical Thompson sampling** | Ideas that share a pair or a part pool their results, so new ideas start with a sensible guess. | Each pick samples up to about 2× as many nodes as there are ideas, not history [S]. | Yes, but it needs a strict tree. Our ideas share several parts, so we must choose one hierarchy [P]. | The paper's experiments "confirm" its theory, but no head-to-head numbers were found [P]. | A (weak) | No crate | **Second-wave test** |
| 4 | **Greedy / subsampled greedy** | Always back the best-looking option, possibly among a random subset of options. | No source states this | Yes. The theory covers "many options relative to budget" [S], which is our situation. | Plain greedy beat the alternative (subsampled UCB) in simulation [S]. Subsampled greedy is proven near-best for win/lose rewards [P]. | A (theory and simulation) | Hand-write, small | **Test as an alternative to fixed 10% exploration** |
| 5 | **`parzen` performance preset** | TPE written in Rust, with its internal model capped at a fixed size. | Model memory and update work are flat [S]. The raw trial log still grows linearly [S]. Pick cost is not stated. | Supports conditional, categorical and integer settings [S]. Untested at 10,000 ideas. | No published results. Benchmark folders exist but were not read [P]. | C | Yes. Same seed, settings and order give the same picks [S]. | **Leading within-idea challenger** |
| 6 | **Mutate-the-best** ((1+1), Nevergrad's discrete portfolio) | Keep the best settings, change one or two, and keep the change if it is better. | No source states this | Per idea; natural for grids | Nevergrad calls it "excellent" for mixed discrete settings. The documentation itself labels this "questionable rules of thumb" and gives no numbers [S]. | B | Hand-write | **Core of the fixed card; keep** |
| 7 | **CMA-ES** | Moves and reshapes a bell-shaped "search cloud" toward good results. | State size depends on the number of settings (about 100 numbers for 10 settings), not on history [S]/[P]. | Optuna's version has no categorical settings and no changing search space [S]. A "with margin" variant handles stepped numbers [P]. | AmiBroker recommends it as "significantly faster" [S]. This is a vendor claim. | B | Yes: `fcmaes-core`, `cmaes`, and `cmaes-lbfgsb` (which includes restarts) [S] | **Optional refiner for ordered numeric settings** |
| 8 | **MAP-Elites + bandit scheduler** | Keeps the best result per "cell", and a bandit chooses which generator (a rule for proposing new settings) to use next. | Memory equals the number of cells [P]. Parents are picked uniformly at random [P]. | One cell per idea. Conditional mutation is custom work. | Its improved successor (CMA-MAE) beat plain MAP-Elites on all 5 test domains, e.g. 64.9 vs 41.6 [S]. Continuous problems only. | A (not our domain) | `elites` v0.1.0; `symbios-genetics` (seeded) [S] | **Borrow the archive idea only** |
| ref | **Optuna TPE** (current) | Splits past tests into good and bad groups and proposes settings that look like the good group. | **No** [S] | Handles conditional settings [S] | Optuna recommends it for 100–1,000 trials [P] | B | Python only. The `rustuna` prototype is 14.7× faster but still slows as history grows [S]. | **Replace** |

**Ruled out:**
- **Gaussian-process methods** (HEBO, Ax, TuRBO). Their cost grows with the cube of history [S].
- **BOHB.** It uses TPE models [P], so it inherits TPE's growth.
- **Hyperband.** It needs a cheap partial test [S], and we have no evidence that a shorter test window predicts the full result.
- **Sequential Halving.** It is a fixed-budget "find the best one" method [S]. At most it could serve as a periodic pruning step.
- **irace.** It needs shared test cases across configurations [S].
- **Retail-tool genetic algorithms** (MT5, NinjaTrader). These handle one strategy with a flat parameter list at a time [S]/[P].

## 3. Best combination for us

1. **Pick the idea:** use discounted Thompson sampling, and test TS-UCB alongside it.
   - The reward is "did this test beat the idea's current 32nd-best score". This keeps the method independent of the scoring rule (untested).
   - Draw one value per idea once per round of 1,000 tests, then share out that round's tests. Without this batching, every pick costs 10,000 draws [P].
2. **Tune within the idea:** use the fixed card (mutate around the best, with 10% exploration) as the default. Use `parzen`'s performance preset as the challenger.
3. **Avoid repeats:** keep a per-idea "already tried" set, capped at that idea's grid size, not at history (design, untested).
4. **Later:** add hierarchical Thompson sampling once we choose one hierarchy. Add CMA-ES for the best ideas' ordered settings.

**Why this combination:**
- It is the only family where the "stays flat" claim has any support.
- Our life of 50–150 million tests over about 10,000 ideas sits right at the "many options" boundary that Bayati et al. study [S]. In that regime they found plain greedy choices do well [S].

## 4. Top options against the fixed card

The fixed card holds, per idea: the 32 best results, running counts, small tweaks around the best, and 10% exploration.

- **Thompson sampling / TS-UCB.**
  - Fits on top of the card. It needs about 2–3 extra numbers per idea plus one fade-rate setting.
  - Without fading, an idea's numbers go stale as its best settings get found. The discounted version exists for exactly this [S].
- **Hierarchical Thompson sampling.**
  - Needs extra small cards for shared parts (pair, entry, and so on).
  - Each idea can have only one parent [P], so we must choose which shared part it inherits from.
- **Greedy (Bayati).**
  - Suggests the card's 10% exploration may be more than needed, because many options give "free exploration" [S].
  - This is shown under a simplified model [P], so we test it rather than assume it.
- **`parzen`.**
  - Its "good group" is capped at 25 trials [S], close to the card's 32. The two are comparable in spirit.
  - Its raw log grows [S]. We would need to discard old trials, and nobody has tested `parzen` in that mode.
- **Mutate-the-best.** This is the card's tweak rule. The 32 best give it several starting points instead of one.
- **CMA-ES.**
  - About 100 numbers per idea [S].
  - It cannot handle categorical or conditional settings [S], so it can only assist the card, not replace it.
- **MAP-Elites.**
  - The card is essentially a one-cell elite archive.
  - Picking parents uniformly is what later methods improved on [S]/[P]. Our bandit layer plays that "smarter selection" role.

## 5. Proven, plausible, unknown

**Proven** (by sources):
- Optuna's samplers and storage grow with history [S]:
  - per-pick work: [S];
  - the in-memory snapshot of all trials: [S];
  - the measured slowdown: [S], grade C.
- CMA-ES state does not depend on the number of past tests [S]/[P].
- Bandit theory for many options is published [S].
- Retail trading tools use genetic algorithms, CMA-ES or grids, one strategy at a time [S].

**Plausible but unmeasured:**
- That Thompson sampling, greedy and mutate-the-best stay flat in practice.
- That the two-layer design beats random picking.
- That the "beat the 32nd-best" reward works for Sharpe, profit and R².
- That the capped "already tried" set is cheap enough.

**Unknown:**
- Any forex or trading evidence for any of these methods.
- Real pick cost at 10⁶–10⁷ tests. No source measures any method beyond about 50,000 trials.
- Whether a useful single hierarchy exists for hierarchical Thompson sampling.
- How to count trials honestly for overfitting checks. Even the reference tool calls the trial count "a judgement call" [S].

## 6. Pre-registered experiment

**Before running:** commit this section, plus the landscape code, with a timestamped hash. Nothing below changes after the first run.

**The made-up landscape.**
- 10,000 synthetic ideas, each with 2–10 grid settings, some of them conditional.
- Scores are a smooth surface plus a fixed, seeded "noise" term. The same settings always return the same score.
- 100 **planted good answers** are hidden in 50 ideas.
- 20 decoy ideas contain near-copies of planted answers that score just below them.
- 1,000 new ideas join at round 5,000, and 10 of these hold planted answers.
- Each landscape has its own seed, separate from the chooser's seed.

**Candidates:**
- **R:** matched random picking. It uses the same per-round budget, never repeats a test, and spreads tests evenly across ideas.
- **C:** fixed card, with ideas chosen at random.
- **T:** Thompson sampling plus the fixed card.
- **U:** TS-UCB plus the fixed card.
- **P:** Thompson sampling plus `parzen` (performance preset).
- **G:** greedy plus the fixed card, with no 10% exploration.
- **O:** Optuna TPE, run only to 20,000 tests, as a learning reference.

**Runs:**
- **Learning runs:** 10,000 rounds × 1,000 tests = 10⁷ tests. 30 landscape seeds, with every candidate run on the same 30 landscapes (paired).
- **Cost runs:** 3 seeds.

**Measures:**
1. Best score found, as a fraction of the best planted score.
2. Share of planted answers found, per 500-round block.
3. Repeat rate, and near-copy rate (results within one grid step of an already-found result).
4. Cost per pick (median and 99th percentile) at 10⁴, 10⁶ and 10⁷ tests.
5. Memory at the same three points.
6. Restart time.
7. Determinism: 3 reruns with the same seed must produce byte-identical picks.

**Statistical test:**
- Compare each candidate with R using the Wilcoxon signed-rank test. This test compares two methods seed by seed on the same landscape, and does not assume bell-shaped results.
- The test is one-sided: we only ask whether the candidate does better than R.
- Apply a Holm correction across the 5 candidates. This adjusts the pass threshold so that testing several candidates does not produce lucky passes.

**Pass line** (a candidate must meet all of these):
- Final share of planted answers is at least 1.5× R's median, with a corrected p below 0.01.
- Best score beats R on at least 24 of 30 seeds.
- Planted answers in the late-joining ideas are found at least as often as R finds them (no lost exploration).
- Repeat rate is 0, and near-copy rate is no higher than R's.
- Cost per pick at 10⁷ is no more than 1.2× its value at 10⁴, and below 0.1 ms (1% of the cheapest backtest).
- Memory grows by no more than 10% between 10⁶ and 10⁷ tests, not counting the capped "already tried" sets.
- Same seed always gives the same picks.

**Decision rule:**
- Among the candidates that pass, the one with the highest planted-answer share wins. If two are within 5%, the cheaper one wins.
- If **no candidate passes**, we do not adopt any learning chooser. We go back to the evidence before building further.

(Checked against 84 fetched sources. Verify spend: $1.87)
