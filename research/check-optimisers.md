## Claim-by-claim check

| # | Claim (short) | Cited source | Verdict | Grade | Note |
|---|---|---|---|---|---|
| 1 | ES/DE/PSO/(1+λ) have fixed-size state independent of trial count | none | NO SOURCE | D | Plausible, but no source states cost or memory is history-independent. Report marks it *(unverified)* for DE and PSO. |
| 2 | Surrogate methods (GP, RF, KDE) grow with history | none directly (SMAC3 alphaXiv page) | PARTLY | C | Only GP "cubic scaling O(n³)" appears, in an AI-generated summary. No measured scaling for RF or KDE. |
| 3 | CMA-ES has O(n²) time and space | Loshchilov GECCO'14 | SUPPORTED | A | "The original CMA-ES has O(n2) time and space complexity." |
| 4 | CMA-ES cost does not depend on number of prior trials | same | PARTLY | A | O(n²) is per-evaluation in n. History-independence is inferred, not stated. |
| 5 | Optuna CmaEsSampler does not support categorical | Optuna docs | SUPPORTED | B | "this sampler does not support CategoricalDistribution." |
| 6 | CmaEsSampler does not support dynamic search space | Optuna `_cmaes.py` | SUPPORTED | B | Warns "`CmaEsSampler` does not support dynamic search space." |
| 7 | CMA-ES has no native grid handling; you must round | Optuna docs | PARTLY | B | `with_margin=True` handles stepped Int/Float; CatCmawmSampler on OptunaHub handles categoricals. |
| 8 | fcmaes-core has active CMA-ES with ask/tell | docs.rs fcmaes-core | SUPPORTED | B | "active CMA-ES… ask/tell methods on DE, jSO, CMA-ES…" |
| 9 | cmaes-lbfgsb, basin and optimizer crates have CMA-ES | crates.io / GitHub / docs.rs | SUPPORTED | B | cmaes-lbfgsb: "CMA-ES"; basin: "CMA-ES, differential evolution"; optimizer: "CmaEsSampler" behind the `cma-es` feature. |
| 10 | sep-CMA-ES has linear time and space | ResearchGate; LM-CMA arXiv | SUPPORTED | A | ResearchGate is unreadable. The LM-CMA paper says "O(n) time and space complexity algorithms such as… sep-CMA-ES". |
| 11 | LM-CMA reduces cost to O(mn) | LM-CMA arXiv | SUPPORTED | A | "time and memory complexity of the sampling to O(mn)". |
| 12 | sep/LM variants only help for large n; no benefit at n ≤ 10 | same | PARTLY | A | Paper targets n>100. Optuna also says sep-CMA "outperforms CMA-ES on separable functions", a non-size benefit. |
| 13 | IPOP/BIPOP: no source found; flat if population capped | none | NO SOURCE | D | IPOP/BIPOP is defined as increasing population, so cost is flat only if you cap it. Report flags it unverified. |
| 14 | IPOP/BIPOP handles multimodal Sharpe surfaces | none | NO SOURCE | D | Generic "escape local minima" language only. Nothing about Sharpe surfaces. |
| 15 | "Write IPOP/BIPOP yourself as a wrapper" | none | NOT SUPPORTED | B | cmaes-lbfgsb already lists "IPOP… BIPOP… restart strategy". |
| 16 | (1+λ)/discrete (1+1) has O(n) state, history-independent | none | NO SOURCE | D | Reasoned, not sourced. |
| 17 | Nevergrad: PortfolioDiscreteOnePlusOne excellent for mixed discrete settings | Nevergrad optimization.rst | SUPPORTED | B | Quote matches. The docs call these "Questionable rules of thumb"; no benchmark. |
| 18 | Nevergrad ML guide recommends it for mixed spaces with a good initial guess | Nevergrad ML page | SUPPORTED | B | "PortfolioDiscreteOnePlusOne is quite a natural choice when you have a good initial guess." |
| 19 | TwoPointsDE excellent in many cases, incl. very high num_workers | Nevergrad optimization.rst | SUPPORTED | B | Quote matches. Rule of thumb, no numbers. |
| 20 | HEBO paper: evolutionary solvers naturally handle categorical/integer variables | arXiv 2012.03826 | NOT SUPPORTED | A | Fetched text is the abstract only. That sentence is not there. |
| 21 | DE exists in Rust (fcmaes-core, math-optimisation L-SHADE, optimizer DESampler) | docs.rs ×3 | SUPPORTED | B | fcmaes: "De… ask/tell"; math-optimisation: "L-SHADE"; optimizer: "DESampler". |
| 22 | DE per-idea population: 20 × 10,000 = 200,000 individuals | none | SUPPORTED | D | Arithmetic only. |
| 23 | PSO: no advantage over DE; thinner evidence; no good Rust crate | Nevergrad (implicit) | PARTLY | C | Nevergrad lists "PSO is excellent in terms of robustness". The report's "poor" verdict is opinion. |
| 24 | NgIohTuned is a meta-optimizer that adapts to budget, workers and parametrisation | Nevergrad docs | SUPPORTED | B | Quote matches. |
| 25 | NGOpt stores every candidate (recalled) | none | NO SOURCE | D | Honestly flagged *(unverified)*. |
| 26 | SMAC paper says RFs "scale well with number of observations" | alphaXiv SMAC3 | PARTLY | C | The words come from an AI overview page, not the JMLR paper. The JMLR paper claims RF efficiency for "higher dimensional and complex spaces". |
| 27 | SMAC RF is trained on growing history, so it breaks flat cost | none | NO SOURCE | D | Reasoning only. No measured RF training cost. |
| 28 | SMAC3 supports multiple levels of conditionalities | SMAC3 JMLR | SUPPORTED | B | "SMAC3 supports multiple levels of conditionalities". |
| 29 | SMAC has the best native conditional support of the group | SMAC3 JMLR | PARTLY | B | The comparison is not made. BoTorch changelog lists a "Conditional kernel GP for hierarchical search spaces". |
| 30 | HEBO is GP-based, so it grows with history | none | PARTLY | C | GP O(n³) is in the alphaXiv summary. No HEBO-specific scaling is measured. |
| 31 | HEBO won the NeurIPS 2020 BBO competition | arXiv 2012.03826v1 | SUPPORTED | A | "HEBO… won the NeurIPS 2020 black-box optimisation competition." |
| 32 | The competition had small budgets, not millions of trials | same | NOT SUPPORTED | D | Not in the fetched text. |
| 33 | HEBO is "strongest evidence in this report" | HEBO arXiv v6 | SUPPORTED | A | "significantly outperforms… on 108… tasks comprising the Bayesmark benchmark." The report gives no number. |
| 34 | TuRBO maintains m trust regions simultaneously | Eriksson et al. NeurIPS'19 | SUPPORTED | A | "TuRBO maintains m trust regions simultaneously." |
| 35 | TuRBO local GPs cap data, so cost is bounded | same | NOT SUPPORTED | A | Paper says local models, not a data cap. Report flags "unverified in detail". |
| 36 | TuRBO is continuous only | same | PARTLY | A | Formulated on Ω=[0,1]^d, but there is no explicit statement that discrete or conditional spaces are unsupported. |
| 37 | GP fitting costs far more than a 10 ms backtest | none | NO SOURCE | D | The 10 ms figure is not in any source. |
| 38 | Ax: model fitting is O(n³), limited to a few hundred observations | Ax/BoTorch MOO tutorial slides | NOT SUPPORTED | C | The fetched slides contain no O(n³) or "few hundred" statement. The cubic claim appears only in the alphaXiv summary. |
| 39 | BoTorch has categorical and mixed-space GPs | BoTorch CHANGELOG | PARTLY | B | Mixed-space optimisation and `NumericToCategoricalEncoding` are listed. No explicit categorical GP entry is visible. |
| 40 | BoTorch latest changelog has conditional-kernel GP for hierarchical spaces | BoTorch CHANGELOG | SUPPORTED | B | 0.18.0: "Conditional kernel GP for hierarchical search spaces (#3284)." |
| 41 | A 2023 discussion noted Ax flattens such spaces | BoTorch discussion #1835 | PARTLY | C | The original poster says "It seems that they flatten". Maintainers do not confirm. |
| 42 | ASHA keeps per-rung lists that grow with configurations | ASHA arXiv | NO SOURCE | D | The algorithm tracks rungs, but memory growth is not discussed. Flagged *(unverified)*. |
| 43 | BOHB's model is TPE-like and grows with history | arXiv 2003.05689 | NOT SUPPORTED | A | The cited page is an HPO review abstract with no BOHB content. SMAC3 JMLR does say "BOHB's TPE models". |
| 44 | ASHA paper: methods comfortably beat random search | learningsys ASHA | PARTLY | A | Said only for benchmark 2: "all methods comfortably beat random search". |
| 45 | Hyperband/ASHA decide budget, not which config to try | none | PARTLY | A | ASHA samples configs randomly and promotes by rung (Alg. 2). Fits the claim. |
| 46 | Rust ecosystem summary: optimizer has categorical params, journal persistence, CMA-ES and DE samplers | docs.rs optimizer | SUPPORTED | B | "CategoricalParam… JournalStorage… CmaEsSampler… DESampler". |
| 47 | basin has CMA-ES and a steady-state GA | basin README | SUPPORTED | B | Also lists differential evolution, which the report omits. |
| 48 | Bloom filter / "already tried" table suggested | none | NO SOURCE | D | Own design suggestion, flagged. |
| 49 | ES/DE/(1+λ) revisit points as they converge | none | NO SOURCE | D | Plausible but unsourced. |

## Corrections

- **Wrong or missing citations.** Four claims point to sources that do not contain them:
  - The O(n³) GP claim cites a slide deck that has no such statement.
  - The BOHB/TPE claim cites an HPO review abstract.
  - The "evolutionary solvers handle categoricals" quote is not in the HEBO abstract that was fetched.
  - "The paper says RF scales well" is actually an AI summary on alphaXiv, not the SMAC3 paper.
- **IPOP/BIPOP is not a gap.** The report says it found no source and would write it yourself. The Rust crate `cmaes-lbfgsb` already ships IPOP and BIPOP restarts. Optuna deprecated its own restart option in v4.4.0 and moved it to OptunaHub.
- **CMA-ES on discrete spaces is understated.** Optuna's `with_margin=True` (CMA-ES with margin) handles stepped int/float parameters, and CatCmawmSampler covers categoricals. The report says "round grid values" as the only option.
- **PSO is dismissed against Nevergrad's own guidance.** Nevergrad rates it "excellent in terms of robustness". The report offers no counter-evidence.
- **"Strongest evidence" for HEBO lacks any number.** The Bayesmark result (108 tasks) is the only quantified claim. The "small budgets" caveat is unsourced.
- **BoTorch discussion overstated.** The claim that Ax flattens such spaces is a user's guess, not a maintainer statement.
- **SMAC3 conditionality** is real, but "best of the group" is not established. BoTorch now has a conditional-kernel GP.
- **Nevergrad "recommendation" overstated.** The docs label these "Questionable rules of thumb" and give no benchmark numbers.
- **Core claim unmeasured.** The report says state is flat for ES/DE/PSO and grows for surrogates. No source measures per-trial cost or memory at any scale. This is a plausible design argument, not a finding.

## Key measured numbers

| Result | Source |
|---|---|
| CMA-ES O(n²) time and space; sep-CMA O(n); LM-CMA O(mn), useful at n > 1000 with m = 20–30 | Loshchilov GECCO'14 (A) |
| HEBO: first place at NeurIPS 2020 BBO; "significantly outperforms" on 108 Bayesmark tasks | arXiv 2012.03826 (A) |
| TuRBO robot pushing (14D, 10K evals, batch 50): CMA-ES and BOBYQA are runners-up; TuRBO-1 reaches ~9.4 reward after 2K samples versus EBO's 8.3 after 30K | Eriksson et al. (A) |
| ASHA: >1000 configs in ~40 min on 25 workers (10× speedup on benchmark 1, linear on benchmark 2; both measured in time to a good config) | learningsys ASHA (A) |
| ASHA: 500 workers, ~3× faster than Vizier to reach perplexity below 80; best test perplexity 76.6 | learningsys ASHA (A) |
| ASHA best config in a second experiment: test perplexity 58.1 (56.3 after fine-tuning) | learningsys ASHA (A) |
| SMAC3 multi-fidelity: best in the middle of the run, beats Dragonfly throughout and BOHB later (HPOBench, figure only, no numbers) | SMAC3 JMLR (B) |
| math-optimisation constrained benchmark (6 problems): cobra 5/6 solved; cobyla-ms 3/6; cmaes 2/6; lshade+pen 0/6; bo+pen 0/6. Constrained problems only, not your chooser task. | docs.rs math-optimisation (B) |

No source gives per-trial cost, memory at 10,000 ideas × 20,000 rounds, or benchmark wins for (1+λ), DE or PSO on conditional grids.