# Bandit and budget-allocation methods for choosing which ideas get backtests

**Evidence caveat.** My search quota ran out partway through. I could read only search snippets, plus one fetched abstract (Bayati et al.), not full papers. Cost and memory figures marked "(my analysis)" come from the algorithms' standard structure, not from a source. I found no published results on forex or trading-strategy search for any method here. All "learns well" evidence is therefore indirect.

## Framing that matters for the verdicts

- **Each pick is a new setting, not a repeat of the same measurement.** A backtest is deterministic, so a pick is a draw from an idea's distribution of scores over its grid. The goal is the best setting found, not the best average. That makes this closer to a "max-bandit" than a classic mean-reward bandit (my analysis; I did not retrieve a source).
- **Many-armed theory applies to the settings, and roughly to the ideas.** [Bayati et al.](https://arxiv.org/abs/2002.10121) study the regime where the number of arms k ≥ √T. They find that subsampling arms is key and that UCB over all arms is suboptimal. In simulation, a plain greedy rule that always picks the empirically best arm beats subsampled UCB. They attribute this to a "free exploration" effect. With about 10⁴ ideas and about 10⁸ tests, you sit right at the k ≈ √T boundary. Inside one idea, the settings grid is clearly many-armed.
- **Scoring-rule agnosticism.** Sharpe-type scores are heavy-tailed. A reward defined as "beat a running quantile of all scores" is a 0/1 outcome. A constant-memory streaming quantile estimator can track that quantile. This works unchanged for Sharpe, profit and R² (my design suggestion, untested).

## Methods

### 1. Thompson sampling over ideas (Gaussian or Beta, per-idea sufficient statistics)
- **What it is:** Keep a small posterior per idea, sample once from each, and spend the next test on the idea with the highest draw.
- **Cost and memory:** Updating an idea is O(1) in time and memory, using only a count, mean and sum of squares (my analysis). A full sweep over K = 10,000 ideas is O(K) per round. Spread across 1,000 picks, that is about 10 draws per pick. The Rust crate [trashpanda](https://crates.io/crates/trashpanda) describes its Thompson sampling as Beta-based. Nothing in the algorithm grows with history.
- **Thousands of ideas with conditional settings:** Handles the thousands of ideas, but it says nothing about settings inside an idea. New ideas simply start from a prior, so joining mid-run is easy.
- **Evidence it learns:** [TS-UCB](https://arxiv.org/pdf/2006.06372) reports that Thompson sampling is a "solution of choice" for bandits. It also reports that the state-of-the-art information-directed sampling needs roughly three orders of magnitude more compute than Thompson sampling or TS-UCB. That is general bandit evidence, not search-specific. Stationarity is a weak point, because an idea's "arm" changes as its best settings get found. Discounted and sliding-window variants exist ([discounted TS](https://arxiv.org/pdf/2305.10718), [sliding-window TS](https://www.researchgate.net/publication/341687161_Sliding-Window_Thompson_Sampling_for_Non-Stationary_Settings)). Exponential discounting keeps memory O(1) per idea (my analysis).
- **Rust:** A hand-rolled version is about 50 lines. trashpanda v0.1.0 has [UCB, Thompson and LinUCB](https://crates.io/crates/trashpanda), but it is very new. Its Thompson sampling uses Beta posteriors, so it only suits 0/1 rewards. A seeded ChaCha RNG gives deterministic picks.
- **Verdict: good fit** as the idea-level layer. It is cheap, flat, deterministic and handles arrivals. It needs a good reward definition and discounting.

### 2. UCB variants (UCB1, subsampled UCB, TS-UCB)
- **What it is:** Pick the idea with the highest optimistic score, which is the mean plus an exploration bonus.
- **Cost and memory:** O(1) per update and O(K) per full scan, the same as Thompson sampling (my analysis). The deterministic index is a plus.
- **Evidence it learns:** Bayati et al. (above) say plain UCB is sub-optimal when there are many arms. [TS-UCB](https://arxiv.org/pdf/2006.06372) reports gains over Thompson sampling on synthetic and real datasets.
- **Conditional settings:** Not addressed. UCB only handles the arm layer.
- **Rust:** trashpanda has UCB. A hand-rolled version is trivial.
- **Verdict: partial.** It works, but it is no better than Thompson sampling here. Its bonus assumes bounded or sub-Gaussian rewards, which Sharpe is not.

### 3. Subsampled greedy for the settings layer
- **What it is:** Randomly pick a modest subset of arms, then play the empirically best one in it.
- **Cost and memory:** Constant per pick, with no history re-read (my analysis).
- **Evidence it learns:** [Bayati et al.](https://arxiv.org/abs/2002.10121) show that a subsampled greedy approach is rate-optimal in the many-armed regime and beats subsampled UCB empirically. Their results are for a Bayesian model with i.i.d. arm rewards. Your settings have structure that I believe could be exploited further, but I did not verify that.
- **Conditional settings:** A natural fit if each idea keeps a per-setting-value tally of how often values led to top-quantile scores. Conditional settings then exist only where their parent part exists (my design suggestion).
- **Rust:** Hand-rolled only.
- **Verdict: good fit** as the within-idea layer. It is the simplest rule with the best direct evidence, though that evidence is not from your domain.

### 4. Hierarchical Thompson sampling (HierTS)
- **What it is:** Thompson sampling over a tree of related arms, so ideas that share an entry, exit, filter or pair share statistical strength.
- **Cost and memory:** [Hong et al. (ICML 2022)](https://proceedings.mlr.press/v162/hong22a/hong22a.pdf) derive closed-form posteriors for Gaussian rewards in multi-armed and contextual linear bandits. A pick walks a tree of fixed height (my reading). Memory is one small record per tree node (my analysis). The paper's exact cost statement was cut off in my snippet.
- **Evidence it learns:** The paper shows gains over non-hierarchical Thompson sampling in its own experiments. I did not see the details, and it has no trading evidence.
- **Thousands of ideas:** Fits very well. Your ideas already form a tree: pair and timeframe, then entry, exit and filter. A new idea inherits a prior from its parts, which helps the cold-start problem for ideas joining mid-run.
- **Rust:** None found. It is a re-implementation of Gaussian updates over a tree.
- **Verdict: good fit.** Partial pooling across ideas that share parts gives sensible priors for new ideas.

### 5. Successive halving and Sequential Halving
- **What it is:** Give many candidates a small budget, drop the worse half, and repeat with more budget for the survivors.
- **Cost and memory:** [Karnin et al.](https://proceedings.mlr.press/v28/karnin13.pdf) call Sequential Halving parameter-free for a fixed budget of T pulls. Per-arm state is small. The rounds are fixed in advance (my analysis).
- **Evidence it learns:** It is theoretically strong at identifying the best arm. It targets best-arm identification, not continuous exploration.
- **Conditional settings and new ideas:** Poor. A fixed bracket structure does not accommodate ideas joining mid-run without restarting a bracket. It also has no mechanism for settings inside an idea.
- **Rust:** None found.
- **Verdict: partial.** It is useful as a periodic pruning step, not as the main chooser.

### 6. Hyperband
- **What it is:** Run several successive-halving brackets with different trade-offs between number of candidates and budget per candidate.
- **Cost and memory:** Per-trial state is small. But it needs a cheap partial-evaluation dimension (a "fidelity"). Optuna's [HyperbandPruner](https://optuna.readthedocs.io/en/stable/reference/generated/optuna.pruners.HyperbandPruner.html) consumes intermediate values, and your backtests return one number. A shorter data window might serve as a fidelity. I have no evidence that early performance on a shorter window predicts later performance for forex strategies.
- **Evidence it learns:** The [JMLR paper](https://www.jmlr.org/papers/volume18/16-558/16-558.pdf) reports a good configuration after the first bracket in about 20 minutes, where other searchers had not reached that error rate after 12 hours. The [abstract](https://www.researchgate.net/publication/326109067_Hyperband_A_novel_bandit-based_approach_to_hyperparameter_optimization) reports over an order-of-magnitude speedup on deep-learning and kernel problems. Its configurations are sampled at random inside each bracket (my reading), so it does not learn across brackets.
- **Rust:** None found.
- **Verdict: poor as the main chooser.** Without a trustworthy cheap fidelity it has nothing to halve on. It is worth revisiting if you add a short-window pre-test.

### 7. BOHB (Hyperband plus a model-based sampler)
- **What it is:** Hyperband for budget allocation plus a TPE-style density model to propose configurations.
- **Cost and memory:** [Falkner et al.](https://arxiv.org/pdf/1807.01774) pair Hyperband with Bayesian optimisation using a density model. Because it keeps observations to fit that model, I expect per-pick cost to grow with history, like TPE (my inference). That breaks your hard rule.
- **Evidence it learns:** Strong on neural-net benchmarks, with no trading evidence.
- **Rust:** None found.
- **Verdict: poor.** It carries the same history-growth problem as Optuna.

### 8. Racing: F-race and irace
- **What it is:** Evaluate a set of configurations on a sequence of test cases and eliminate losers with a statistical test as evidence accumulates.
- **Cost and memory:** The [irace paper](https://cyberleninka.org/article/n/685727) describes F-race as using the Friedman test, with surviving configurations ranked by rank-sum or mean cost. The [package reference](https://cloud.r-project.org/web/packages/irace/refman/irace.html) lists the F-test, t-test, and Bonferroni- and Holm-corrected t-tests. Racing needs results on shared instances, which are not meaningful across 10,000 ideas with different settings spaces. I believe irace stores a configurations-by-instances matrix, but I did not verify it.
- **Conditional settings:** irace supports conditional parameters. The package reads the AClib/PCS parameter format. I believe it encodes conditions natively, but I did not verify that from the snippet.
- **Evidence it learns:** Widely used for algorithm configuration. The sources I read are about tuning solvers, not trading, and I found no evidence at your scale.
- **Rust:** None found. R only.
- **Verdict: poor.** The design is batch-oriented and instance-based. It does not map onto one-shot deterministic backtests across ideas.

### 9. MAP-Elites and quality-diversity bandit selectors
- **What it is:** Keep an archive of best-known solutions across a grid of descriptors, with a bandit choosing which generator to use next.
- **Evidence:** I saw only titles and snippets, for example [Multi-Emitter MAP-Elites](https://arxiv.org/pdf/2007.05352). I did not verify cost, memory or fit, and the evidence for your use is thin.
- **Verdict: partial, unverified.** It may help with "avoid near-copies", but I did not confirm it.

## Missing pieces worth building into any pick
- **Repeat avoidance:** This is not a bandit feature. A counter-based permutation over each idea's mixed-radix grid index gives sampling without replacement. Seeded, it uses no stored history (my design suggestion).
- **Rust availability:** [trashpanda](https://crates.io/crates/trashpanda) is the only dedicated bandit crate I verified, and it is v0.1.0. A [research PR](https://github.com/ruvnet/RuVector/pull/793) in another repo implements UCB1 and Thompson sampling in Rust, but it is not a standalone library. I could not complete a search for Hyperband or racing crates, so "none found" means "none seen".

## Top 3 for your needs

1. **Hierarchical Gaussian Thompson sampling over ideas.** Use per-node count, mean and variance with exponential discounting. Pool statistics across shared parts (pair, entry, exit, filter) so new ideas inherit priors. Compute reward as "beat a streaming quantile of all scores" to stay scoring-rule agnostic. Sources: [HierTS](https://proceedings.mlr.press/v162/hong22a/hong22a.pdf) and [discounted TS](https://arxiv.org/pdf/2305.10718). Its cost is flat and deterministic. Hand-rolling it is the main work.
2. **Subsampled-greedy settings selection within each idea.** Pick the empirically best from a random subset of candidates, using per-setting-value success tallies that respect conditions. Add a counter-based permutation to avoid repeats. Source: [Bayati et al.](https://arxiv.org/abs/2002.10121).
3. **Periodic Sequential Halving as an idea-pruning gate.** Retire clearly losing ideas at fixed intervals so the active set shrinks. Source: [Karnin et al.](https://proceedings.mlr.press/v28/karnin13.pdf). Treat it as optional. It is the weakest of the three because it is batch-oriented.

**Strongest unresolved risk:** none of this has been validated against matched random picking on forex data. I recommend building a harness that runs each candidate against a matched random chooser before committing.