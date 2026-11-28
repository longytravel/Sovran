# Scaling evidence for the chooser: Optuna samplers, constant-time ask/tell options, and Rust crates

**Evidence limits.** My web searches ran out partway through, so some checks were left undone (marked "unchecked" below). I found no published measurement of any Optuna sampler at 10^5–10^7 trials. The largest figures are a few thousand trials, from issues and blog posts. Everything beyond that is extrapolation from complexity tables, and I mark it as such.

## 1. What the evidence says about Optuna

- **Optuna's own complexity table.** Per trial, the [sampler docs](https://optuna.readthedocs.io/en/stable/reference/samplers/index.html) list:
  - Random: O(d).
  - TPE: O(d·n·log n).
  - GP: O(n³).
  - CMA-ES: O(d³).
  - NSGA-II/III: O(m·p²), where m is the number of objectives and p the population size.
  - QMC and Grid: O(d·n).
  - Here d is the number of parameters and n the number of finished trials.
- **Even Random is not flat.** The docs say the table omits the "O(n) to collect the completed trials" cost. Random's true cost is therefore O(d+n).
- **Optuna's own recommended budgets.** TPE is recommended for 100–1,000 trials, GP for up to about 500, and CMA-ES for 1,000–10,000. Nothing in Optuna's recommendations covers 10^6 or more.
- **Measured TPE slowdowns (anecdotal, small n):**
  - [Issue #6777](https://github.com/optuna/optuna/issues/6777), a trivial objective: the first 250 trials took 15 s and the last 250 of 1,000 took about 42 s. Memory grew near-linearly at about 16 KB per trial. The cause given is that every sampling call re-reads the full trial list and refits the Parzen estimators.
  - [A user blog post](https://medium.com/@vojtechmolek/speeding-up-optuna-sampling-and-objective-computation-1fbb179b5edd) (an old Optuna version) reports 1.5 hours per 100 trials after 2,000 had finished. Marking about 1,800 failed trials as FAIL cut that to 20–30 minutes. At about 9,000 trials it was still 20–30 minutes per 100 trials, so the slowdown is driven by the count of COMPLETE trials.
  - Extrapolation: at 10^6 trials, per-pick cost is orders of magnitude above your 10–250 ms backtest. Memory would reach roughly 16 GB at 16 KB per trial.
- **GP.** [Optuna 4.4](https://medium.com/optuna/announcing-optuna-4-4-ece661493126) confirms GPSampler is O(N³) per trial. Speedups (about 60× between v4.4 and v4.6, per [this write-up](https://github.com/nabenabe0928/my-skills/issues/1)) are constant-factor, because the kernel parameters are re-optimised at each trial. See also [4.6 notes](https://medium.com/optuna/announcing-optuna-4-6-a9e82183ab07).
- **Multi-objective TPE.** [v4.0 made it about 300× faster](https://medium.com/optuna/significant-speed-up-of-multi-objective-tpesampler-in-optuna-v4-0-0-2bacdcd1d99b) (200 trials, 3 objectives: about 3 s versus about 1,000 s). The same article says it was "basically impossible" past hundreds of trials before the fix. Optuna's fixes are constant-factor or algorithmic improvements, not a flat-cost design.
- **CMA-ES.** [Issue #798](https://github.com/optuna/optuna/issues/798) says the sampler re-reported all trials to the `cma` library on every trial, which was slow with thousands of trials. I did not confirm whether that has been fixed.
- **Storage and framework overhead.**
  - [RDBStorage](https://medium.com/optuna/optunas-rdb-storage-is-now-significantly-faster-0292897c9d15) was optimised in 4.1 for tens of thousands of trials (tested up to 50,000). `get_all_trials` is the hot call.
  - [JournalStorage](https://medium.com/optuna/distributed-optimization-via-nfs-using-optunas-new-operation-based-logging-storage-9815f9c3f932) keeps an in-memory snapshot of the whole database.
  - So the framework itself holds O(n) state. A flat chooser cannot live inside Optuna's study/trial model, whichever sampler it uses.
- **AutoSampler.** [Docs and discussion](https://github.com/optuna/optuna/discussions/5747) show it picks GP only for small, non-conditional numeric problems, and uses TPE when there are categorical or conditional parameters. Your problem would get TPE, so it inherits TPE's growth.

## 2. Per-method assessment

| Method | What it is | Per-pick cost / memory vs. history | 10k ideas + conditional grids | Learning evidence | Rust | Verdict |
|---|---|---|---|---|---|---|
| **Optuna TPE** | Splits past trials into good and bad, fits a kernel density to each, and picks settings likelier under "good". | O(d·n·log n) per pick ([docs](https://optuna.readthedocs.io/en/stable/reference/samplers/index.html)). Memory about 16 KB per trial ([#6777](https://github.com/optuna/optuna/issues/6777)). | Handles conditional spaces. A 10k-way categorical "idea" choice is weakly modelled (my inference, no source). | Good at small budgets. The [Optuna paper](https://arxiv.org/pdf/1907.10902) shows TPE+CMA-ES rarely worse than random (1/56 cases). | No (Python). | **Poor.** Violates the flat-cost rule. |
| **Optuna GP** | A Gaussian-process surrogate with an acquisition function. | O(n³) per pick ([4.4 notes](https://medium.com/optuna/announcing-optuna-4-4-ece661493126)). | Not meant for conditional spaces. AutoSampler hands conditional problems to TPE. | Strong sample efficiency at under about 500 trials. | No. | **Poor.** |
| **Optuna CMA-ES** | An evolution strategy that adapts a Gaussian search distribution. | O(d³) in theory ([docs](https://optuna.readthedocs.io/en/stable/reference/samplers/index.html)). The Optuna wrapper re-reported history ([#798](https://github.com/optuna/optuna/issues/798)), so I could not confirm flatness. | No. It is continuous and has no conditional parameters in this setup. | Recommended for 1,000–10,000 trials. | Yes (section 3). | **Partial.** Only as a per-idea numeric optimiser. |
| **Optuna NSGA-II** | A genetic algorithm that selects on Pareto rank. | O(m·p²), so flat in n in principle ([docs](https://optuna.readthedocs.io/en/stable/reference/samplers/index.html)). | Handles it, but it is built for multi-objective and the population does not scale to 10k ideas. | Optuna's documented default for multi-objective only. I found no evidence for your setting. | No. | **Poor.** |
| **Optuna QMC / Random** | A low-discrepancy sequence (QMC) or uniform random picking. | O(d) to O(d·n) ([docs](https://optuna.readthedocs.io/en/stable/reference/samplers/index.html)). | Handles it, but does not learn. | Baseline only. | Trivial to write. | **Poor** as a chooser. Useful as the matched-random control. |
| **AutoSampler** | An OptunaHub wrapper that switches between GP, TPE, NSGA and others. | Inherits the cost of whatever it selects, which would be TPE here. | As TPE. | Only blog benchmarks. Thin. | No. | **Poor.** |
| **`parzen` crate** | A TPE implementation in Rust with conditional, categorical and integer support. | Its README snippet says one preset's "estimator memory and update work therefore do not grow with the number of completed trials" ([repo](https://github.com/moderately-ai/parzen)). An `optuna_compatible` preset uses the full history. I could not read the full text of the flat-memory claim. | Claims conditional and grouped spaces. Not tested at 10k ideas. | None published that I found. | Yes. MSRV 1.89. Deterministic for a fixed seed, config and observation order. | **Partial, most promising.** It is new and unproven, so benchmark it. |
| **`tpe` crate (sile)** | A per-parameter TPE with `ask`/`tell`. | Unchecked. I expect it stores all observations, so O(n) (my inference). | Univariate. Conditional settings must be handled by you. | Implements the classic TPE papers. No benchmarks seen. | Yes. [v0.3.1, Apr 2026](https://lib.rs/crates/tpe). Earlier releases were 2020–2022. | **Partial.** It is a good base to fork with a bounded window. |
| **`cmaes` crate** | CMA-ES in Rust. | Optimiser state is O(d²), flat in history (CMA-ES design, not measured here). | No. Continuous only. | The [crate page](https://crates.io/crates/cmaes/0.2.1) claims it performs well on noisy, non-convex problems. No benchmarks seen. | v0.2.2 ([crates.io](https://crates.io/crates/cmaes)), by one author. There are also [haru_cmaes](https://docs.rs/haru_cmaes/latest/haru_cmaes/) and [cmaes-lbfgsb v0.1.0](https://crates.io/crates/cmaes-lbfgsb). | **Partial.** Fits only as a per-idea numeric helper. |
| **`egobox`** | A Rust toolbox for Bayesian optimisation with mixture-of-GP surrogates. | A GP is O(n³) in the data, so it is not flat. This is general GP theory, not measured. | Supports mixed integer and categorical variables. Not for 10^5 or more points. | Research-grade, with a citable paper. [v0.42.0](https://crates.io/crates/egobox-ego), actively released. | Yes. | **Poor** for your scale. |
| **`hyperopt-rs`** | An Optuna-shaped Rust facade that wraps the `tpe` crate. | As the `tpe` crate. | As the `tpe` crate. | None found. | Yes ([docs](https://docs.rs/hyperopt-rs/latest/hyperopt_rs/)). Maturity unknown. | **Poor.** It adds the framework's history storage. |
| **`argmin`** | A Rust crate of numerical optimisers. | Not searched, so unchecked. From memory it is a solver toolkit, not an ask/tell chooser. | No. | None. | Yes. | **Poor** fit (unchecked). |

## 3. Libraries with constant-time ask/tell

I found no library whose ask/tell cost is documented as flat while keeping the full history. What I did find:

- **CMA-ES.** The state is a mean, a step size and a d×d covariance matrix. Nothing grows with history, so it is naturally flat. It is continuous only and does not suit conditional, categorical "ideas" without wrapping.
- **Bounded or decayed TPE.** `parzen` claims this, but I could not read the details.
- **Bandits and count-based statistics.** Per-arm sufficient statistics give O(1) update and pick, or O(log n) with a heap. These were outside my angle and are not searched here.

## 4. Practical implications for your chooser

These are my inferences, not sourced findings.

- **Optuna cannot meet the flat-cost rule.** At best it can be run with a custom flat storage and a hand-rolled sampler, at which point Optuna adds nothing.
- **Split the problem in two.** Use a flat-cost chooser over the 10,000 ideas (bandit-style). Within each idea, use a small bounded-memory model over its 2–10 grid settings.
- **Dedupe memory is flat per grid.** A bitset or hash set per idea is bounded by grid size, not by history.
- **Fixed-seed determinism is straightforward.** It needs a counter-based RNG and a fixed processing order for updates.
- **Matched-random control.** Keep a seeded random chooser as the baseline. Add QMC or random-with-dedupe as a second control.

## 5. Top 3 for your needs

1. **Bounded-window or decayed TPE per idea, using `parzen` or a fork of `tpe`.**
   - Why: it is the only Rust option I found that claims flat memory and update cost, conditional settings and determinism.
   - Caveat: the claim comes from a README snippet, so verify it on a 10^7-pick soak test before adopting.
2. **A custom hierarchical bandit over ideas, with simple per-idea statistics.**
   - Why: it gives O(1) cost, trivial restarts and handles new ideas joining mid-run.
   - Caveat: this was not part of my angle, so I have no evidence on how well it learns. Other researchers should cover it.
3. **`cmaes` crate as an optional numeric helper inside ideas.**
   - Why: it has flat state and is Rust-native.
   - Caveat: it does not natively handle grids, conditions or noisy Sharpe scores. I found no benchmark evidence for your setting.

**Not recommended:** any Optuna sampler (TPE, GP, NSGA-II, AutoSampler), `egobox` and `hyperopt-rs`. They break the flat-cost rule or add history-holding framework overhead.