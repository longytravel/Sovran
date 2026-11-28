# Fact-check: "What trading-strategy tools use to choose the next backtest"

## Claim table

| # | Claim (short) | Cited source | Verdict | Grade | Note |
|---|---|---|---|---|---|
| 1 | No independent benchmark of any tool's search quality vs random exists | none (absence claim) | NO SOURCE | D | Unverifiable from the sources. AmiBroker's docs cite a CEC2005 benchmark for CMA-ES. |
| 2 | MT5 GA population is 64–256, sized from the number of combinations | MT5 docs | SUPPORTED | B | "Population size… may range from 64 to 256." |
| 3 | MT5 stops on a convergence rule (15–31 generations plus extra generations) | MT5 docs | SUPPORTED | B | "15 generations are tested in all optimizations"; one third extra for convergence. |
| 4 | MT5 caches results after each generation, so runs can be interrupted | MT5 docs | SUPPORTED | B | "intermediate results are saved in cache after… each generation". |
| 5 | MT5 GA triggers automatically above 1M (32-bit) or 100M (64-bit) steps | MT5 docs | SUPPORTED | B | Quoted thresholds match. |
| 6 | MT5 per-pick cost and memory are flat | MT5 docs | PARTLY | B | The docs give a population-based run size but no memory figures. The report itself calls the cache growth an inference. |
| 7 | MT5 takes a flat parameter list (no conditionals) | MT5 docs | PARTLY | B | The docs don't say so either way. This is an inference. |
| 8 | MQL5 article describes MT5's GA mechanics (fitness-proportional selection, single-point crossover) | mql5.com/articles/2225 | PARTLY | C | It describes a generic "simple GA", not MT5's Fast Genetic Algorithm. It also covers R packages. |
| 9 | No MT5 benchmark vs random search found | MT5 docs | SUPPORTED | B | The docs only say "almost of the same quality", which is a vendor claim. |
| 10 | AmiBroker ships SPSO, Tribes and CMA-ES, selected as spso / trib / cmae | AmiBroker docs | SUPPORTED | B | The docs list all three engines and the same names. |
| 11 | AmiBroker docs "don't state complexity"; only Runs and MaxEval are shown | AmiBroker docs | NOT SUPPORTED | B | The docs state "at most 900*(N+3)*(N+3) backtests". |
| 12 | CMA-ES is flat per pick and independent of history | AmiBroker docs | PARTLY | B | The docs say each restart doubles the population, up to 1024× at 10 runs. The "independent of history" part is the report's inference. |
| 13 | CMA-ES can increase steps beyond its initial estimate (5.13 notes) | AmiBroker 5.13 readme | SUPPORTED | B | Quote: "ability to increase number of steps over initially estimated value". |
| 14 | AmiBroker smart optimisers don't suit categorical or conditional settings | AmiBroker docs | SUPPORTED | B | "work best in continuous parameter spaces… binary… not suited". |
| 15 | The author recommends CMA-ES as significantly faster | AmiBroker readme | SUPPORTED | C | "To find solutions significantly faster I can recommend CMA-ES". |
| 16 | Third-party guide calls CMA-ES the "most capable" and a great default | openalgo.in | SUPPORTED | C | "the most capable; a great default that converges fast". |
| 17 | Those CMA-ES claims are "unbenchmarked" | AmiBroker docs | PARTLY | C | The docs cite CEC2005 benchmark links, but the report didn't fetch or evaluate them. |
| 18 | Rust `cmaes` v0.2.2, "about 12k downloads", MIT/Apache | crates.io | PARTLY | B | The version and license are right. The page shows 27,157 all-time and 6,867 recent downloads. |
| 19 | A `haru_cmaes` crate exists | docs.rs | SUPPORTED | B | haru_cmaes 2.0.1, MIT OR Apache-2.0. |
| 20 | StrategyQuant seeds random strategies, then evolves them | SQ docs | SUPPORTED | C | "first generates initial population of random candidates". |
| 21 | StrategyQuant "claims tens of new unique strategies per second" | SQ docs | NOT SUPPORTED | C | Not in the fetched page. The only throughput claim fetched is Build Alpha's "thousands per second". |
| 22 | SQ lists population limit, dead ends and overfitting risk as downsides | SQ docs | SUPPORTED | C | "more prone to overfitting, it is basically an optimizaiton process". |
| 23 | SQ's own wording is hedged ("in theory") | SQ docs | SUPPORTED | C | "in theory it should lead to strategies better than…". |
| 24 | StrategyQuant and Build Alpha are closed source | none | NO SOURCE | D | Not stated in the sources. |
| 25 | Build Alpha backend is a GA with an ML overlay; ML reviews results and modifies settings | buildalpha.com | SUPPORTED | C | "A genetic algorithm searches… while machine learning reviews results." |
| 26 | Build Alpha selects among 7,000+ signals; mechanism opaque | buildalpha NT page | SUPPORTED | C | "7,000+ signals". The page gives no cost or complexity figures. |
| 27 | Build Alpha's Vs Random test: must beat the best random strategy | buildalpha NT page | SUPPORTED | C | "If your 'real' strategy can't beat the best random strategy…" |
| 28 | freqtrade lists six Optuna samplers | freqtrade docs | SUPPORTED | B | NSGAII, TPE, GP, CmaEs, NSGAIII, QMC are all listed. |
| 29 | NSGAIII "most versatile" is an opinion, not a benchmark | freqtrade docs | SUPPORTED | B | "has proven to be the most versatile" with no data. |
| 30 | TPE cost is O(d·n log n); 1.5 h for 100 trials after 2,000 | Medium blog | SUPPORTED | C | Both numbers match. The blog got back to 20–30 min per 100 trials by marking failed trials as FAIL. |
| 31 | A physics paper saw linear per-trial TPE growth, so total time is quadratic | arXiv 2206.09223 | NOT SUPPORTED | A | The fetched text is only the abstract, which is about sampling efficiency and says nothing about TPE timing. |
| 32 | NSGA samplers show periodic spikes but are bounded | none | NO SOURCE | D | Not in any fetched source. |
| 33 | freqtrade doesn't use Optuna's conditional-space support | freqtrade docs | NO SOURCE | D | The docs show flat Integer/Decimal/Categorical spaces. Optuna's conditional-space support is not in the sources. |
| 34 | rustuna issue: 100-param multivariate TPE, 10,000 trials, 239 s → 16.25 s (14.7×) | GitHub #289 | SUPPORTED | B | Numbers match. It is a prototype measured on shared hardware. |
| 35 | rustuna result is "still history-dependent" | GitHub #289 | SUPPORTED | B | The issue is about "long trial histories". |
| 36 | QuantConnect offers only Grid Search and Euler Search | LEAN CLI docs | SUPPORTED | B | Two strategies listed. |
| 37 | QuantConnect takes only min, max and step, plus constraints like "Drawdown <= 0.25" | LEAN CLI docs | SUPPORTED | B | Matches the wizard text. |
| 38 | QuantConnect strategies are "not learners" | LEAN CLI docs | PARTLY | B | Grid is exhaustive. Euler is described only vaguely ("gradually works towards smaller optimizations"). |
| 39 | NinjaTrader has Default (brute force) and Genetic optimisers | NT8 docs | SUPPORTED | B | The page says the Genetic one "skips parameter combinations likely… weak". |
| 40 | NT GA settings: generations, crossover rate, minimum performance for early end | NT7 docs | SUPPORTED | B | Properties listed as GO: # of Generations, Crossover Rate, Minimum Performance. |
| 41 | NT staff say it optimises around good "seeds" (support forum) | none | NO SOURCE | D | No forum source was fetched. |
| 42 | NT docs concede GA finds only approximate optima | NT7 docs | SUPPORTED | B | "GA will find approximate optimum solutions." |
| 43 | TradeStation genetic optimiser works the same way | TradeStation help | SOURCE UNREADABLE | D | Not fetched. |
| 44 | DSR uses trial count and cross-trial Sharpe variance; effective independence "often estimated through clustering" | Wikipedia | SOURCE UNREADABLE | D | Not fetched. The MetricGate formula uses N and an iid-normal approximation, with no cross-trial variance or clustering. |
| 45 | DSR memory is O(1) (counters and running moments) | none | NO SOURCE | D | The MetricGate formula needs the selected strategy's skew, kurtosis and T. Nothing says O(1). |
| 46 | Correlated trials make effective N smaller; N is a judgement call | MetricGate | SUPPORTED | C | "in practice N is a judgement call". |
| 47 | PBO is the probability that the in-sample best underperforms the OOS median; implemented in MQL5 | mql5.com/24095 | SUPPORTED | B | The article counts splits where the logit is ≤ 0, i.e. below-median rank, and gives MQL5 code. |
| 48 | PBO needs a 3610 × 1300 returns matrix of 35.8 MB, which breaks flat memory | mql5.com/24095 | PARTLY | B | The dimensions are right and 3610×1300×8 B ≈ 35.8 MiB, but "35.8 MB" isn't in the fetched (truncated) text. The engine pre-aggregates into S×N block sums. |
| 49 | PBO is expensive and run once at the end; DSR is cheap and online | mql5.com/24095 | NOT SUPPORTED | B | The article measures "0.2 seconds" for all 12,870 splits. |
| 50 | AmiBroker guide advises few dials and not optimising on all data | openalgo.in | SUPPORTED | C | "use few dials… never optimise on all your data". |
| 51 | Build Alpha adds Monte Carlo, noise and random-baseline tests | buildalpha | SUPPORTED | C | All three are listed on the pages. |
| 52 | DSR is Sharpe-specific | MetricGate | SUPPORTED | C | The formulas are all Sharpe-based. |
| 53 | "Every retail tool uses GA, CMA-ES/swarm or grids"; population-based ones have flat cost and memory per pick | all above | PARTLY | C | The fetched tools do use these methods. The flat-cost part is unmeasured (see rows 6, 12). |
| 54 | Top-3 recommendations (GA layer, CMA-ES refiner, DSR plus baseline) beat random picking | none | NO SOURCE | D | The report admits it found no evidence of this. |

## Corrections

- **AmiBroker complexity.** The report says the docs "don't state complexity". They do: at most 900·(N+3)² backtests, and "as few as 500–900 CMA-ES steps" for a 1M-point 3-parameter grid. These figures are vendor-stated, not independently benchmarked.
- **CMA-ES is not strictly flat.** AmiBroker's docs say each restart doubles the population, up to 1024× at 10 runs, so the cost per pick grows with restarts.
- **Rust download count.** The report says "about 12k downloads", but crates.io shows 27,157 all-time and 6,867 recent.
- **StrategyQuant throughput.** The "tens of strategies per second" figure is not in the cited page.
- **Quadratic TPE claim.** The arXiv abstract does not support "linear per-trial growth, quadratic total". The O(d·n log n) figure comes from the Medium blog, which in turn cites the Optuna webpage.
- **PBO is cheap, not expensive.** The MQL5 article reports 0.2 s for 12,870 splits. Its engine reduces the data to an S×N block-sum matrix (here 16×1300), because log returns are additive. A T×N matrix is only needed if you don't aggregate as you go, so the "breaks flat memory" conclusion is overstated.
- **MQL5 article 2225.** It describes a generic GA and other methods, not MT5's built-in Fast Genetic Algorithm.
- **Unsourced items.** The NinjaTrader forum "seeds" claim, the NSGA "periodic spikes" claim, the Optuna conditional-space point, and the closed-source claims have no fetched source.
- **Unreadable sources.** TradeStation and Wikipedia DSR were not readable, so claims resting on them cannot be verified.
- **AmiBroker CMA-ES benchmark.** The report calls the CMA-ES performance claims unbenchmarked, but the docs cite CEC2005 comparison links, which the report did not examine.
- **Overall.** All "learns well" claims are at best vendor documentation (grade B/C), which the report mostly acknowledges. No source measures search quality against random picking.

## Key measured numbers

| Number | Source |
|---|---|
| MT5 GA: population 64–256; 15 generations minimum, up to 31; convergence extension = ⅓ of generations; auto-triggers at >1M (32-bit) / >100M (64-bit) steps; runs = pop × (unconditional + convergence generations) | MT5 docs |
| AmiBroker CMA-ES: ≤ 900(N+3)² backtests worst case; 500–900 steps for a 1M-point 3-D grid; default 5 restarts; population doubles per run (1024× at 10 runs) | AmiBroker docs |
| AmiBroker Tribes: default MaxEval 1000 (good for 2–3 dims), 5 runs; "multiply tests ×10 per added dimension" | AmiBroker docs |
| Exhaustive grid sizes: 100² = 10⁴, 100³ = 10⁶, 100⁴ = 10⁸, 100⁵ = 10¹⁰; maximum search space 2⁶⁴ | AmiBroker docs |
| Optuna TPE: O(d·n log n); 1.5 h per 100 trials after 2,000 done; 20–30 min per 100 after pruning ~1,800 trials to FAIL (at trial ~9,000) | Medium blog |
| rustuna prototype, 100 params, 10,000 trials, 3 seeds: 239.07 s → 16.25 s (14.7×); last 1,000 trials 43.68 s → 2.67 s (16.4×); independent TPE almost no speedup | GitHub #289 |
| NinjaTrader example: 21 × 11 = 231 brute-force backtests | NT8 docs |
| QuantConnect cloud example: 100 backtests, 8 min, $0.38; nodes $0.15–0.60/h | LEAN CLI docs |
| DSR example (T = 120, N = 10): SR 0.1760 per period, SR* 0.1443, PSR 0.9662 → DSR 0.6289; DSR 0.1020 at N = 1000 | MetricGate |
| CSCV: 16 blocks of 225 rows, 12,870 splits, 1,300 configs, 3,610 rows; ~134M additions; 0.2 s total runtime; 5% PBO cut-off is a convention | MQL5 article 24095 |
| `cmaes` crate: 27,157 all-time downloads, 6,867 recent, v0.2.2 | crates.io |