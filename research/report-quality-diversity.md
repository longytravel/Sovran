# Quality-diversity and evolutionary choosers for the forex strategy search

**Evidence caveat.** My search quota ran out partway through. I did not get sources for DEAP, pymoo's conditional-variable handling, island-model scaling, or any Rust GA crate other than two small ones. Those items are marked "unverified" below. Claims marked **(inference)** are my own reasoning, not a source's finding. I found no source testing any of these methods on forex strategy settings, so no evidence here is domain-specific.

## What the QD family offers

Quality-diversity (QD) methods keep a bounded archive of the best known solution per niche. Memory is set by the number of niches, not by the number of trials. That matches your flat-cost rule. The weak spot is learning speed. Most QD methods pick parents at random from the archive. They do not model which ideas or settings are promising.

## 1. MAP-Elites (grid archive)

- **What it is:** it keeps the best solution in each cell of a user-defined grid, picks an occupied cell at random, mutates its occupant, and replaces the occupant if the child is better.
- **Cost and memory:** [Mouret & Clune](https://arxiv.org/pdf/1504.04909) state that it only looks up the current occupant of the cell, which is O(1). Parents are sampled uniformly from the archive, so the only thing that changes is how many cells are filled and how good they are. Memory is the number of cells, independent of history.
- **Thousands of ideas with conditional settings:** not natively. It needs a fixed descriptor space and genome. **(Inference)** The natural mapping is one cell (or a few) per idea, with settings as the genome. Conditional settings would need custom mutation that only touches settings that exist for that idea. That is simple to build but is custom work.
- **Evidence it learns:** the authors report it beat grid search and random sampling in their tests ([paper](https://arxiv.org/pdf/1504.04909)). Those are robotics and benchmark tasks, not noisy financial scores. [Flageat & Cully](https://arxiv.org/pdf/2006.14253) note it is elitist by design, which makes it very sensitive to noise in fitness. They propose "deep grid" MAP-Elites as a fix. If your Sharpe scores are noisy across data splits, this matters.
- **Rust:** the [`elites` crate](https://crates.io/crates/elites) (v0.1.0) is a generic implementation. [`symbios-genetics`](https://crates.io/crates/symbios-genetics) also lists MAP-Elites. I could not assess the maturity of either; assume early-stage.
- **Verdict: partial.** It is O(1) per pick and deterministic with a seeded RNG, but uniform parent choice does not learn which of the 10,000 ideas deserve budget.

## 2. CVT-MAP-Elites

- **What it is:** MAP-Elites with a fixed number of Voronoi regions, so the archive size does not grow with the number of descriptor dimensions.
- **Cost and memory:** [Vassiliades et al.](https://arxiv.org/pdf/1610.05729) say the nearest-centroid lookup is O(log k) on average and O(k) worst case. k-d trees can speed it up. Building the tessellation is a one-off cost. Memory is k cells.
- **Thousands of ideas with conditional settings:** same limits as the grid version. It helps only if you describe each trial with many descriptors, such as trade count, drawdown, and correlation to other strategies.
- **Evidence it learns:** k = 10,000 kept performance in the maze task up to 36 dimensions ([alphaxiv summary](https://www.alphaxiv.org/abs/1610.05729)). In the hexapod task, k = 100,000 was significantly worse ([paper](https://arxiv.org/pdf/1610.05729)). More cells is not always better.
- **Rust:** `symbios-genetics` lists CVT-MAP-Elites. Python reference code is in [pymap_elites](https://github.com/resibots/pymap_elites). It would be easy to re-implement.
- **Verdict: partial.** It is a good bounded "diversity and near-copy" layer. It is not a chooser on its own.

## 3. CMA-ME and CMA-MAE

- **What it is:** MAP-Elites archiving combined with CMA-ES emitters. Each emitter is a Gaussian search distribution that adapts toward archive improvement.
- **Cost and memory:** I did not find a per-pick cost statement. **(Inference)** Each emitter holds a mean and covariance of size d², which is small for 2–10 settings. But you would need many emitters.
- **Thousands of ideas with conditional settings:** no. It is designed for continuous spaces. Your settings are discrete grids with conditional existence. Emitters per idea would also add up to 10,000 or more.
- **Evidence it learns:** [Fontaine et al.](https://arxiv.org/pdf/1912.02400) report that CMA-ME more than doubles MAP-Elites' QD-score on their benchmarks. They also show gains in Hearthstone. [CMA-MAE](https://dl.acm.org/doi/pdf/10.1145/3583131.3590389) addresses CMA-ME's weaknesses: abandoning the objective too early, struggling on flat objectives, and poor results on low-resolution archives. It also reports that plain MAP-Elites gets worse as archive resolution rises.
- **Rust:** none found. Pyribs (Python) has it.
- **Verdict: poor.** The method assumes continuous parameters and does not fit conditional discrete grids.

## 4. Novelty search (and novelty with local competition)

- **What it is:** it rewards behaviours far from past ones, measured by distance to the k nearest neighbours in an archive of past behaviours.
- **Cost and memory:** this breaks your rule. [Lehman & Stanley](https://www.cs.swarthmore.edu/~meeden/DevelopmentalRobotics/lehman_ecj11.pdf) say nearest-neighbour calculations get more demanding as the archive grows. They discuss capping archive size. A capped archive stays flat, but you lose memory of old regions.
- **Thousands of ideas with conditional settings:** only if you define a behaviour distance. It ignores the objective unless blended.
- **Evidence it learns:** strong on deceptive maze and robotics tasks. I found nothing on tuning parameters for a score such as Sharpe. Pure novelty does not "find the best settings".
- **Rust:** `symbios-genetics` lists novelty search with a configurable novelty/fitness blend.
- **Verdict: poor.** Use it only as a capped de-duplication score, not as the chooser.

## 5. Genetic algorithms (DEAP, pymoo, custom)

- **What it is:** a fixed-size population is evolved by selection, crossover and mutation.
- **Cost and memory:** per pick is O(population × genes) for a generation, or O(1) for steady-state variants. Memory is the population size. **(Inference; no source found.)**
- **Thousands of ideas with conditional settings:** [pymoo](https://www.egr.msu.edu/coinlab/blankjul/pymoo-rc/customization/mixed_variable_problem.html) supports mixed variable types via per-variable operators. I did not verify built-in support for conditional or hierarchical variables. A [pymoo maintainer](https://github.com/anyoptimization/pymoo/discussions/254) recommends writing your own sampling, crossover and mutation for unusual genomes. DEAP: unverified.
- **Evidence it learns:** none specific to this problem. StrategyQuant's own docs say its [genetic mode](https://strategyquant.com/doc/strategyquant/different-build-modes/) can reach dead ends, is limited by population size, and is more prone to overfitting. They also say it may beat random generation.
- **Rust:** I did not verify any crate. `symbios-genetics` lists SimpleGA and NSGA-II. A steady-state GA is easy to write yourself.
- **Verdict: partial.** A population of 10,000+ ideas is awkward for a GA. It would work better as a within-idea mutation operator than as the top-level chooser.

## 6. Island models

- **What it is:** several sub-populations evolve separately and exchange a few members now and then.
- **Evidence:** I found no source. **(Inference)** Islands could map to groups of ideas such as pairs or timeframes. Memory stays flat if each island is bounded. Migration is deterministic if scheduled by round number, not wall-clock time.
- **Rust:** unverified.
- **Verdict: partial.** It is a useful structure for parallel batches, but I can't point to evidence on learning quality.

## 7. Genetic programming for trading (StrategyQuant-style)

- **What it is:** it evolves entry and exit rule trees over generations. [StrategyQuant](https://strategyquant.com/doc/how-to-create-strategies-in-sqx/) offers random generation and genetic evolution, and keeps top results in a "Databank".
- **Cost and memory:** the databank size and population are fixed by the user. [One StrategyQuant example](https://strategyquant.com/blog/strategy-building-process-forex/) uses 200 strategies for 30 generations, then restarts from scratch, with a databank of 2,000. Restarts are a cheap way to keep exploring.
- **Thousands of ideas with conditional settings:** it searches rule structure, whereas you have a fixed idea list with settings. The mismatch is large.
- **Evidence it learns:** the vendor says random generation is [less prone to overfitting](https://strategyquant.com/doc/strategyquant/different-build-modes/). A [forum post](https://strategyquant.com/forum/topic/genetic-vs-random-generation/) claims 99.9% of generated strategies are overfitted. That is anecdotal. A [vectorial GP paper](https://arxiv.org/pdf/2504.05418) used populations of 3,000 and randomised training windows to curb overfitting. I found no head-to-head against Bayesian tuning.
- **Rust:** StrategyQuant is closed-source, commercial software. No Rust version.
- **Verdict: poor.** It solves a different problem (structure discovery). Its useful borrowings are the fixed-size databank and periodic restarts.

## 8. Multi-emitter bandit schedulers (the "which operator next" layer)

- **What it is:** pyribs' [BanditScheduler](https://docs.pyribs.org/en/stable/supported-algorithms.html) with multiple emitters (Cully 2021) uses a bandit to decide which emitter gets the next batch.
- **Cost and memory:** **(inference)** a bandit keeps counters per arm, so it is O(arms) and flat.
- **Thousands of ideas with conditional settings:** this is how you could address the main gap in MAP-Elites. Arms could be ideas or idea groups, with reward equal to archive improvement. I did not find the paper's numbers, so treat this as design, not evidence.
- **Rust:** none found. It is a small component to write.
- **Verdict: good fit as an add-on.** It gives plain MAP-Elites the "learn where to spend budget" ability it lacks.

## What is thin or missing

- No source ran QD against Optuna/TPE on a discrete conditional grid with 10,000 groups.
- I have no deterministic-parallel-update evidence for QD. **(Inference)** Insert results in a fixed order (for example by trial ID) to keep same-seed, same-picks behaviour.
- Avoiding repeats is not a native QD feature. **(Inference)** A fixed-size Bloom filter or hash set per idea would cover it, with a false-positive rate that rises over time.
- Rust crates `elites` and `symbios-genetics` are early-stage as far as I could tell.

## Top 3 for your needs

1. **MAP-Elites with one niche per idea, plus a bandit scheduler.** It has flat memory and an O(1) lookup, and the bandit supplies the budget-allocation learning that plain MAP-Elites lacks. Use deep-grid-style re-evaluation if scores are noisy. It is simple to write in Rust and deterministic with a seeded RNG. Biggest risk: no evidence on whether it beats good Bayesian methods in sample efficiency.
2. **CVT-MAP-Elites as a bounded diversity and near-copy filter.** Use it to keep a diverse set of strong results without growth. Lookup cost is O(log k), and k around 10,000 worked in the source study.
3. **A steady-state genetic algorithm with periodic restarts, run per idea group (island-style).** It is flat in memory and easy to implement with custom conditional mutation. Evidence is the weakest of the three, so use it for within-idea setting search, not for choosing between ideas.

**Skip:** CMA-ME/CMA-MAE (continuous only), pure novelty search (cost grows unless capped, ignores score), and StrategyQuant-style GP (wrong problem, closed-source).

**Overall:** these methods fit your hard cost rules well but are weak on proven sample efficiency. I would pair a QD archive and bandit with a cheap per-idea model from another researcher's angle, instead of relying on QD alone.