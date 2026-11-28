Searches work singly; I'll run a few more sequentially.# What trading-strategy tools use to choose the next backtest, and how well it works

**Evidence caveat.** I got only a first batch of searches, and the search tool stopped working before my follow-ups. That batch covered vendor documentation, the Optuna/freqtrade docs, and the DSR/PBO literature. I found no independent benchmark of any commercial tool's search quality against random picking, and none of the tools publishes one. Every "learns well" line below is therefore either thin or a vendor claim. Items marked **[inference]** are my own reasoning, not sourced.

## Key finding

Every retail tool uses one of three things: a small population genetic algorithm (GA), CMA-ES or a swarm, or exhaustive grids. All of them optimise the settings of one strategy at a time. None handles thousands of ideas with conditional settings, and none is built to run for 50–150M evaluations. The population-based ones have flat cost and memory per pick. That is the part worth borrowing. They are not drop-in choosers.

## Method by method

### MetaTrader 5 "Fast Genetic Algorithm"
- **What it is:** A population of parameter sets is randomly crossed, mutated and inverted, and the best descendants are kept.
- **Cost and memory:**
  - It is population-based. The population is 64–256 members, sized from the number of possible combinations.
  - The run stops by a convergence rule: extra generations are tested if a generation between 15 and 31 shows no improvement.
  - Per-pick cost and memory are flat. [Docs](https://www.metatrader5.com/en/terminal/help/algotrading/optimization_types) say results are cached after each generation, so a run can be interrupted. That gives cheap restarts.
  - **[inference]** The cache file grows with tests run, but nothing re-reads it to choose picks.
- **Thousands of ideas with conditional settings:** No. It takes a flat parameter list. It is triggered automatically when the total number of steps exceeds 1M (32-bit) or 100M (64-bit). It is a finite run per strategy, not an endless chooser.
- **Evidence it learns:** Thin. I found documentation only, with no benchmark against random search. A community [MQL5 article](https://www.mql5.com/en/articles/2225) describes the mechanics (fitness-proportional selection, single-point crossover, mutation).
- **Rust:** None. A GA is trivial to re-implement.
- **Verdict: partial.** The flat cost is right, but it has no conditionals and no multi-idea allocation.

### AmiBroker (CMA-ES, Tribes, SPSO)
- **What it is:** Three plug-in optimisers that search a numeric parameter box without testing every combination. [AmiBroker's docs](https://www.amibroker.com/guide/h_optimization.html) name the three: Standard Particle Swarm ("spso"), Tribes ("trib") and CMA-ES ("cmae").
- **Cost and memory:**
  - The docs don't state complexity. The only controls shown are "Runs" and "MaxEval" (evaluations per run).
  - **[inference]** From the algorithms themselves, CMA-ES keeps a d×d covariance matrix plus a small population, so it is independent of history. Tribes and SPSO keep only particle states.
  - The 5.13 [release notes](http://www.amibroker.com/devlog/wp-content/uploads/2008/06/readme5130.html) say CMA-ES can increase the number of steps beyond the initial estimate if needed.
- **Thousands of ideas with conditional settings:** No. It takes ordered numeric parameters with a step size. Categorical choices and conditional settings don't fit. **[inference]** Rounding continuous values onto a grid leaves CMA-ES blind to repeats.
- **Evidence it learns:** Vendor-level only. The author recommends CMA-ES to find solutions significantly faster than the default. [A third-party guide](https://openalgo.in/amibroker/optimization) calls it the most capable and a great default that converges fast. These are unbenchmarked claims.
- **Rust:** Yes. The [`cmaes` crate](https://crates.io/crates/cmaes) (v0.2.2, about 12k downloads, MIT/Apache) is available, and there is a [`haru_cmaes` crate](https://docs.rs/haru_cmaes/latest/haru_cmaes/). I did not check their maturity or determinism.
- **Verdict: partial.** CMA-ES is flat per pick and works well on smooth ordered grids. It is a poor fit for conditional or categorical spaces and has no way to dedupe.

### StrategyQuant X
- **What it is:** It generates random strategies, optionally evolving them with genetic programming. It first creates random strategies as the initial population, then evolves them over successive generations.
- **Cost and memory:** Population-based, so flat per pick. The vendor doesn't give complexity figures. It claims tens of new unique strategies generated and tested every second.
- **Thousands of ideas with conditional settings:** Partly. The strategy structure is evolved, so entry, exit and filter parts vary. [Its docs](https://strategyquant.com/doc/strategyquant/different-build-modes/) say the group of generated strategies is limited by population size. They also list dead ends and overfitting risk as downsides: "more prone to overfitting, it is basically an optimization process."
- **Evidence it learns:** The vendor says evolution "in theory should lead to strategies better than the initial random generation". Its own wording is hedged, and I found no benchmark.
- **Rust:** None. Closed source.
- **Verdict: partial.** It is a useful design pattern (random seeding, then evolution) but is not available as a library.

### Build Alpha
- **What it is:** Its [pages](https://www.buildalpha.com/trading-strategy-generator-software/) say the backend is a genetic algorithm with a machine learning overlay. They also say a genetic algorithm searches while machine learning reviews results and modifies settings.
- **Cost and memory:** Not disclosed. It is closed source.
- **Thousands of ideas with conditional settings:** Unknown. It selects among 7,000+ signals under user constraints, but the mechanism is opaque.
- **Evidence it learns:** None published. What it does offer is a validation workflow. A [Vs Random test](https://www.buildalpha.com/ninjatrader-strategy-generator/) asks whether the real strategy can beat the best random strategy. This is the same idea as your matched-random baseline.
- **Rust:** None.
- **Verdict: poor** as a source of mechanism, because it is a black box. The random-baseline test is worth copying.

### freqtrade hyperopt
- **What it is:** A wrapper over Optuna. [Docs](https://www.freqtrade.io/en/stable/advanced-hyperopt/) list NSGAIISampler, TPESampler, GPSampler, CmaEsSampler, NSGAIIISampler and QMCSampler. They add that "NSGAIIISampler" has proven to be the most versatile. That is a maintainer opinion, not a benchmark.
- **Cost and memory:**
  - It inherits the sampler's cost. TPE is not flat. [One user](https://medium.com/@vojtechmolek/speeding-up-optuna-sampling-and-objective-computation-1fbb179b5edd) reports complexity O(d·n log n) in trial count n. They saw 1.5 hours for 100 trials after 2,000 were already finished.
  - A [physics-benchmark paper](https://arxiv.org/pdf/2206.09223) saw linear growth in per-trial time for TPE, so total time is quadratic.
  - The NSGA samplers show periodic spikes but are otherwise bounded.
- **Thousands of ideas with conditional settings:** No. It optimises one strategy's parameters at a time. Optuna itself supports conditional spaces, but freqtrade doesn't use that to manage many ideas.
- **Evidence it learns:** Anecdotal. I found no controlled comparison against random picking.
- **Rust:** There is an [optuna/rustuna](https://github.com/optuna/rustuna/issues/289) repository. One issue benchmarks multivariate TPE with 100 parameters over 10,000 trials. It shows 239 s falling to 16.25 s (14.7×) after optimisation. That is faster, but still history-dependent. I did not verify how mature rustuna is.
- **Verdict: poor.** It reproduces your current problem.

### QuantConnect / LEAN
- **What it is:** Two strategies only. The [CLI docs](https://www.quantconnect.com/docs/v2/lean-cli/optimization/deployment) offer Grid Search over all combinations, or Euler Search that gradually works toward smaller ranges. Both are exhaustive or refinement methods, not learners.
- **Cost and memory:** Grid search is flat per pick but has no learning. Euler refinement shrinks around the best region.
- **Thousands of ideas with conditional settings:** No. The docs describe parameter min, max and step only, plus constraints such as "Drawdown <= 0.25".
- **Evidence it learns:** None.
- **Rust:** None needed.
- **Verdict: poor.**

### NinjaTrader
- **What it is:** [Two optimisers](https://static.ninjatrader.com/support/helpGuides/nt8/optimize_a_strategy.htm), Default (brute force) and Genetic. The GA skips parameter combinations likely to produce weak results.
- **Cost and memory:** Population-based and flat. Settings include number of generations, crossover rate, and a minimum performance that ends the run early. Staff say it optimises around good "seeds" (support forum).
- **Thousands of ideas with conditional settings:** No.
- **Evidence it learns:** The [docs](https://static.ninjatrader.com/support/helpGuides/nt7/genetic_algorithm.htm) concede that GA will find approximate optimum solutions. There is no benchmark.
- **Rust:** None.
- **Verdict: partial.** Same pattern as MT5.

(TradeStation's [genetic optimiser](https://help.tradestation.com/09_01/tradestationhelp/optimize/genetic_optimization.htm) works the same way: discard the weakest, then mutate and cross.)

## Overfitting controls and how they interact with the chooser

**Deflated Sharpe Ratio (DSR)**
- **What it needs:** The [DSR](https://en.wikipedia.org/wiki/Deflated_Sharpe_ratio) uses the number of trials and the variance of Sharpe estimates across trials. It accounts for trial count and their effective independence, often estimated through clustering.
- **What it costs:** Only counters and running moments, so memory is O(1). This fits the flat-memory rule.
- **Counting trials:** [A calculator reference](https://metricgate.com/docs/deflated-johnson-sharpe-ratio/) says correlated trials make the effective N smaller than the literal count, and in practice N is a judgement call.
- **[inference]** An adaptive chooser deliberately samples near winners, so literal N overstates independence. Log the raw count of tests, the count of distinct ideas, and the count of distinct settings per idea. Maintain a running Sharpe mean and variance per idea.
- **[inference]** At 50–150M tests, the expected best Sharpe of pure noise is large. Any "best found" must be tested against that threshold, not against zero.

**Probability of Backtest Overfitting (PBO), via CSCV**
- **What it is:** The probability that the configuration chosen as best in-sample underperforms the median of all configurations out-of-sample (Bailey et al.). It is [implemented in MQL5](https://www.mql5.com/en/articles/24095).
- **What it costs:** It needs a returns matrix of bars × configurations. The MQL5 example for only 1,300 configurations is a 3610 × 1300 matrix of 35.8 MB. That breaks your flat-memory rule at scale, so run it offline on a shortlist.
- **How it differs from DSR:** PBO's method differs from DSR. DSR is cheap and online; PBO is expensive and run once at the end.

**Walk-forward and out-of-sample splits**
- AmiBroker's [robustness guide](https://openalgo.in/amibroker/optimization) advises using few dials, and never optimising on all your data.
- Build Alpha adds Monte Carlo, noise and random-baseline tests.
- None of these changes how picks are made. They filter results afterwards.

**Design interaction.** The scoring rule (Sharpe by default, but switchable) changes the DSR formula's assumptions. DSR is Sharpe-specific. For profit or R², use a permutation or random-baseline test instead.

## Top 3 for our needs

1. **A fixed-size, seeded, steady-state evolutionary/GA layer per idea, with a hash set to reject repeats.** This is the MT5, NinjaTrader and StrategyQuant pattern. It is flat in cost and memory and trivial to write in Rust. A GA can take categorical and conditional settings if the genome includes "which parts exist". An outer allocator (e.g. a bandit across the 10,000 ideas) is **[inference]**, because no tool here does that. The hash set is the one piece you must keep for dedupe, and it does grow with history. I found no evidence that it beats matched random picking, so measure that yourself.
2. **CMA-ES (the AmiBroker approach) as an optional refiner on ordered numeric settings of a promising idea.** The [`cmaes` crate](https://crates.io/crates/cmaes) exists. It is flat per pick, but it doesn't handle conditional or categorical settings, so use it only as a refiner, not as the main chooser.
3. **DSR with honest trial counting, plus a Build Alpha-style matched-random baseline, as a control layer.** This isn't a chooser, but it is cheap, O(1) in memory, and necessary to tell whether the chooser's winners are real. Run PBO offline on a shortlist only.

**Avoid:** freqtrade/Optuna TPE as the engine (it is your current problem), and QuantConnect grid/Euler (no learning).