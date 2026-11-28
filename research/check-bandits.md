# Fact-check: bandit and budget-allocation methods for backtest selection

## Claim table

| # | Claim (short) | Cited source | Verdict | Grade | Note |
|---|---|---|---|---|---|
| 1 | Bayati et al. study the many-armed regime k ≥ √T | arXiv 2002.10121 | SUPPORTED | A | "many-armed regime, where k ≥ √T" |
| 2 | Subsampling is key; plain UCB is suboptimal there | Bayati | SUPPORTED | A | "conventional UCB algorithm is sub-optimal" |
| 3 | Plain greedy beats subsampled UCB in simulation; "free exploration" | Bayati | SUPPORTED | A | "empirically underperforms compared to a greedy algorithm" |
| 4 | Subsampled greedy is rate-optimal and beats subsampled UCB empirically | Bayati | PARTLY | A | Rate-optimality is for Bernoulli arms. The empirical win is for plain greedy, not subsampled greedy. |
| 5 | Bayati's results are for a Bayesian model with i.i.d. arm rewards | Bayati | PARTLY | A | Abstract says "Bayesian k-armed"; i.i.d. is not stated in the abstract. |
| 6 | 10⁴ ideas and 10⁸ tests sit at k≈√T | none | NO SOURCE | D | Arithmetic is right (√10⁸ = 10⁴), but the 10⁸ figure is an assumption. |
| 7 | TS-UCB calls Thompson sampling a "solution of choice" | arXiv 2006.06372 | NOT SUPPORTED | A | Abstract says "ubiquitous approach"; the quoted phrase is absent. |
| 8 | Information-directed sampling needs ~1000× the compute of TS or TS-UCB | TS-UCB | NOT SUPPORTED | A | Abstract has no such figure; only "negligible additional computational effort". |
| 9 | TS-UCB reports gains over Thompson sampling on synthetic and real data | TS-UCB | SUPPORTED | A | "materially lower regret on a comprehensive suite of synthetic and real-world datasets" |
| 10 | Thompson sampling is O(1) per update; a full sweep is O(K); "~10 draws per pick" over 1,000 picks | none ("my analysis") | PARTLY | D | O(1) update is standard. Sampling every arm each pick is O(K), so the amortisation is unjustified. |
| 11 | trashpanda v0.1.0 has UCB, Thompson and LinUCB; Thompson uses Beta | crates.io | SUPPORTED | B | "Thompson Sampling: Bayesian approach with Beta distributions" |
| 12 | Beta Thompson sampling "only suits 0/1 rewards" | crates.io | NO SOURCE | D | Crate docs don't say this. The README example feeds fractional rewards. |
| 13 | A seeded ChaCha RNG gives deterministic picks in trashpanda | crates.io | NO SOURCE | D | README example uses `thread_rng`; ChaCha is not mentioned. |
| 14 | Discounted TS exists with Gaussian priors for non-stationary bandits | arXiv 2305.10718 | SUPPORTED | A | "DS-TS with Gaussian priors"; regret Õ(√(T·B_T)) for abrupt changes |
| 15 | Sliding-window TS exists | ResearchGate | SOURCE UNREADABLE | D | Not fetched. |
| 16 | HierTS gives closed-form Gaussian posteriors for multi-armed and contextual linear bandits | Hong et al. 2022 | SUPPORTED | A | "posterior has a closed form in multi-armed and contextual linear bandits" |
| 17 | "A pick walks a tree of fixed height"; exact cost statement was cut off | Hong et al. | NOT SUPPORTED | A | Paper states "sampling in HierTS takes O(\|V\|) time", with \|V\| ≤ 2K. It samples all nodes. |
| 18 | HierTS shows gains over non-hierarchical TS in its own experiments | Hong et al. | PARTLY | A | Abstract says experiments "confirm these theoretical findings"; no head-to-head numbers in the text. |
| 19 | Ideas sharing entry, exit, filter and pair form a tree HierTS can use | Hong et al. | PARTLY | A | HierTS needs a tree (one parent per node). Ideas sharing several parts form a DAG. |
| 20 | Sequential Halving is parameter-free for a fixed pull budget | Karnin et al. | SUPPORTED | A | "two novel, parameter-free algorithms … given a target budget of arm pulls" |
| 21 | Sequential Halving targets best-arm identification, not continuous exploration | Karnin et al. | SUPPORTED | A | "Fixed budget … maximize probability of identifying the best arm" |
| 22 | Fixed brackets can't take mid-run arrivals; no settings layer | Karnin et al. | PARTLY | A | Consistent with the algorithm, but the paper never discusses arrivals. This is inference. |
| 23 | Optuna HyperbandPruner consumes intermediate values | Optuna docs | SUPPORTED | B | Example calls `trial.report(intermediate_value, step)` then `should_prune()` |
| 24 | Hyperband reports a good config after bracket 1 in ~20 min; others not there after 12 h | JMLR 16-558 | NOT SUPPORTED | A | Not in the fetched text (truncated). Text says "5× to 30× faster". |
| 25 | Hyperband gives over an order-of-magnitude speedup on deep-learning and kernel problems | ResearchGate / JMLR | SUPPORTED | A | ResearchGate unreadable; JMLR abstract says "over an order-of-magnitude speedup". |
| 26 | Hyperband samples configs randomly in each bracket, so it doesn't learn across brackets | JMLR | SUPPORTED | A | "speeding up random search"; also says it can combine with other samplers. |
| 27 | Hyperband needs a cheap fidelity or resource dimension | JMLR / Optuna | SUPPORTED | A | "predefined resource like iterations, data samples, or features" |
| 28 | A shorter data window predicts later forex performance | none | NO SOURCE | D | The report itself says it has no evidence. |
| 29 | BOHB pairs Hyperband with Bayesian optimisation using a density model | arXiv 1807.01774 | PARTLY | A | Abstract confirms the BO plus bandit combination; "density model" is not in the abstract. |
| 30 | BOHB is strong on neural-net benchmarks | BOHB | SUPPORTED | A | "consistently outperforms both Bayesian optimization and Hyperband" |
| 31 | BOHB per-pick cost grows with history, like TPE | none ("my inference") | NO SOURCE | D | Plausible, not sourced. |
| 32 | F-race uses Friedman test, ranking survivors by rank-sum or mean cost | cyberleninka | SOURCE UNREADABLE | D | Not fetched. |
| 33 | irace offers F-test, t-test, and Bonferroni and Holm t-tests | irace refman | SUPPORTED | B | testType lists all four |
| 34 | irace stores a configurations-by-instances matrix | irace refman | PARTLY | B | Docs mention an "experiments" matrix only for ablation output. |
| 35 | irace supports conditional parameters; reads AClib/PCS | irace refman | NOT SUPPORTED | B | Page only has an `aclib` mode flag for GenericWrapper4AC; conditionals are not mentioned. |
| 36 | Racing "does not map onto one-shot deterministic backtests" | irace refman | PARTLY | B | irace has a `deterministic` option: "evaluated only once per instance". |
| 37 | Racing needs shared instances | irace refman | SUPPORTED | B | Scenario is built on training instances and an instance list. |
| 38 | Multi-Emitter MAP-Elites uses a bandit to pick emitters | arXiv 2007.05352 | SUPPORTED | A | "A bandit algorithm dynamically finds the best selection of emitters" |
| 39 | MAP-Elites may help avoid near-copies | arXiv 2007.05352 | NOT SUPPORTED | A | Report flags this as unverified. The paper shows diversity on six tasks, not trading. |
| 40 | The RuVector PR implements UCB1 and Thompson in Rust, "not a standalone library" | GitHub PR 793 | PARTLY | C | A new crate implements both, but the PR was closed as a stale draft with no measured gain. |
| 41 | Sharpe is heavy-tailed; UCB's bonus assumes bounded or sub-Gaussian rewards | none | PARTLY | D | Karnin assumes rewards in [0,1] and HierTS assumes sub-Gaussian noise. Sharpe's tails are unsourced. |
| 42 | Streaming-quantile reward and counter-based permutation work as designed | none | NO SOURCE | D | Report labels these untested design suggestions. |
| 43 | No published forex or trading evidence for any method | none | NO SOURCE | D | Negative claim; the fetched sources contain none. |

## Corrections

- **HierTS cost is misdescribed.** The report says a pick walks a fixed-height tree and that the paper's cost statement was cut off. The paper says sampling takes O(|V|) with |V| ≤ 2K, because it samples every node. Only the posterior update walks the path to the root. At K = 10⁴ that is O(K) per pick, not O(height). The paper does mention pruning or beam search as an add-on.
- **HierTS needs a tree.** Ideas that share an entry, an exit and a filter have several "parents", so they are not a tree. The "inherit priors from parts" story needs a chosen hierarchy or a different model.
- **The "~10 draws per pick" Thompson figure is wrong as stated.** Standard Thompson sampling draws once per arm per pick, so about K draws per pick, unless picks are batched. Dividing a sweep across 1,000 picks is only valid under an unstated batching design.
- **Two TS-UCB statements are unsupported.** "Solution of choice" and "IDS needs ~3 orders of magnitude more compute" are not in the abstract. The abstract says "ubiquitous approach" and "negligible additional computational effort".
- **UCB verdict contradicts its own evidence.** The report cites TS-UCB as beating Thompson sampling, then concludes UCB "is no better than Thompson sampling here". That conclusion is unsupported.
- **Bayati's empirical win is for plain greedy.** The abstract says plain greedy beats SS-UCB. Subsampled greedy is shown rate-optimal for Bernoulli arms and sublinear-regret more broadly, not shown to beat SS-UCB.
- **The Hyperband "20 minutes vs 12 hours" figure is not in the fetched text.** The supported claims are the 5×–30× speedup and "over an order-of-magnitude".
- **irace claims are overstated.** The sources do not confirm conditional-parameter support, and irace has a `deterministic` flag. "Does not map onto deterministic backtests" is therefore too strong. The real obstacle is that it needs shared instances.
- **Evidence caveat understates what was read.** The report says only one abstract was fetched. Full or near-full text of HierTS, Karnin, JMLR Hyperband and the irace reference was available, which would have settled the HierTS cost question.
- **The RuVector PR is a weak source.** It was closed as a stale draft, and the maintainer noted no measured gain over the static configuration. The report omits this.
- **Unreadable sources.** Sliding-window TS and the F-race description rest on unreadable sources.

## Key measured numbers

- **Bayati et al. (arXiv 2002.10121):**
  - Regime is k ≥ √T; SS-UCB picks Θ(√T) arms.
  - Plain greedy empirically beats SS-UCB.
  - No numeric effect sizes in the abstract.
- **TS-UCB (arXiv 2006.06372):** "materially lower regret" than Thompson sampling, with no numbers in the abstract. The compute-ratio claim is absent.
- **Discounted TS (arXiv 2305.10718):**
  - Regret Õ(√(T·B_T)) for abrupt changes.
  - Regret Õ(T^β) for smooth changes.
- **HierTS (Hong et al. 2022):**
  - Naive joint-posterior sampling is O(K³).
  - HierTS sampling is O(|V|), with |V| ≤ 2K, a gain of O(K²).
  - The posterior update touches the path from the played arm to the root.
- **Sequential Halving (Karnin et al. 2013):**
  - Error probability ≤ 3·log₂n·exp(−T/(8·H₂·log₂n)).
  - Gap to the lower bound is O(H̃ log log n), against O(H̃ log n) previously.
  - Experiments use Bernoulli arms with best arm 0.5 and n = 20, 40, 80. It is reported to outperform baselines and scale better.
- **Hyperband (JMLR 2018):**
  - 5×–30× faster than Bayesian optimisation, and "over an order-of-magnitude speedup".
  - Defaults: η = 3 and s_max = ⌊log_η R⌋.
  - One run costs (s_max+1)·B.
  - GP fitting is O(n³).
- **Optuna HyperbandPruner:**
  - Brackets = ⌊log_rf(max_resource/min_resource)⌋ + 1; the docs recommend about 4–6.
  - TPE needs a default 10 startup trials per bracket, so 4 brackets consume at least 40 trials.
- **BOHB (arXiv 1807.01774):** reported to consistently outperform Bayesian optimisation and Hyperband across toy functions, SVMs, feed-forward and Bayesian neural nets, deep RL and CNNs. No numbers in the abstract.
- **irace refman:** defaults are confidence 0.95, firstTest 5 and eachTest 1. The test choices are F-test, t-test, Bonferroni t-test and Holm t-test.
- **trashpanda:** v0.1.0, about 2.1K SLoC, 1 version published, 492 recent downloads. No benchmarks.
- **RuVector PR 793** (5,000 vectors, dim 96, k = 10, 300 queries):

  | Variant | Recall@10 | Mean latency |
  |---|---|---|
  | StaticDefault (ef=50) | 0.8277 | 293.6 µs |
  | StaticFast (ef=10) | 0.4140 | 86.4 µs |
  | BanditTuned (UCB1) | 0.8277 | 290.5 µs |

  Recall is identical to the static default, so there is no measured gain. The PR was closed as a stale draft. These are not forex results.
- **Multi-Emitter MAP-Elites (arXiv 2007.05352):** six tasks; faster and more diverse than CMA-ME and MAP-Elites. No numeric values in the abstract.
- **No source gives any trading or forex result, nor any scaling measurement at 10⁴ ideas or 10⁸ tests.**