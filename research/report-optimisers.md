# Black-box / hyperparameter optimisers: how per-pick cost and memory scale, and fit for the chooser

**Evidence caveat.** My search budget ran out partway through. Claims with a link come from a source I read. Claims marked *(unverified)* come from my background knowledge. Evidence is thinnest for PSO, DE on conditional grids, and any method's behaviour at 10,000 ideas × 20,000 rounds. I found no benchmark of any method at your scale.

## Key finding

None of these tools is designed for "10,000 separate ideas, each with 2–10 conditional grid settings, with new ideas joining mid-run." The methods that hold flat cost and memory are the **population or strategy-state** ones: ES, DE, PSO and (1+λ). Each keeps a fixed-size state, independent of how many trials it has seen. The **surrogate-model** methods (GP, RF, KDE) are the ones that grow with history: HEBO, Ax/BoTorch, TuRBO, SMAC, BOHB.

The practical design is two-level. A cheap selector picks the idea, and a small bounded-state optimiser per idea picks the settings. With about 2–10 settings per idea, each per-idea state is tiny (see below). Selecting among ideas is another researcher's angle, so I don't cover it.

Because backtests are deterministic, re-testing a grid point is pure waste. ES, DE and (1+λ) all revisit points as they converge. You will need a fixed-size "already tried" filter, such as a Bloom filter or a fixed-size hash table per idea. This is my own suggestion *(unverified)*, but it matters for your "avoid repeats" requirement.

## Method by method

### CMA-ES (full covariance)
- **What it is:** an evolution strategy that samples candidates from a Gaussian and adapts its mean, step size and covariance from the best samples.
- **Cost and memory:** the original has O(n²) time and space complexity in the number of settings n. [Source](http://www.cmap.polytechnique.fr/~nikolaus.hansen/proceedings/2014/GECCO/proceedings/p397.pdf). It does not depend on how many trials came before. For n ≤ 10, that is about 100 floats per idea.
- **Thousands of ideas with conditional grids:** no, not natively. It is continuous. Optuna's CmaEsSampler does not support categorical distributions. See the [Optuna docs](https://optuna.readthedocs.io/en/stable/reference/samplers/generated/optuna.samplers.CmaEsSampler.html). Its source also states that it [does not support a dynamic search space](https://github.com/optuna/optuna/blob/master/optuna/samplers/_cmaes.py). You would run one instance per idea and round grid values.
- **Evidence it learns:** it is a long-established method, but I did not retrieve benchmark evidence on discrete grids. Evidence is thin here.
- **Rust:** yes. [fcmaes-core](https://docs.rs/fcmaes-core/latest/fcmaes_core/) has active CMA-ES with ask/tell. [cmaes-lbfgsb](https://crates.io/crates/cmaes-lbfgsb), [basin](https://github.com/jolars/basin) and the [optimizer crate](https://docs.rs/optimizer/latest/optimizer/) also have CMA-ES.
- **Verdict: partial.** It is flat and fast, but it has no native grid or conditional handling.

### sep-CMA-ES / LM-CMA
- **What it is:** CMA-ES restricted to a diagonal covariance, or a low-rank approximation, to save time and memory.
- **Cost and memory:** sep-CMA-ES has linear time and space complexity. See [Ros & Hansen](https://www.researchgate.net/publication/29625892_A_Simple_Modification_in_CMA-ES_Achieving_Linear_Time_and_Space_Complexity) and [LM-CMA](https://arxiv.org/pdf/1404.5520).
- **Conditional grids and evidence:** the same limits as full CMA-ES. These variants only help when n is large, and your n is ≤ 10.
- **Rust:** I did not verify it. It is a few lines to implement yourself.
- **Verdict: poor.** There is no benefit at n ≤ 10.

### IPOP / BIPOP restarts
- **What it is:** CMA-ES restarted with a larger population each time it stalls, to escape local optima.
- **Cost and memory:** flat, if you cap the population size. I found no source for this in my searches *(unverified)*.
- **Fit for your needs:** it directly serves "keep exploring". It also handles the multimodal Sharpe surfaces that are likely in your search.
- **Rust:** you would write it as a wrapper around any CMA-ES crate.
- **Verdict: partial.** It is a useful wrapper, not a chooser on its own.

### (1+λ)-ES / discrete (1+1) and Nevergrad's DiscreteOnePlusOne
- **What it is:** keep the current best settings, mutate a few, and accept if the result is better.
- **Cost and memory:** O(n) state per idea, independent of history.
- **Thousands of ideas with conditional grids:** this is the most natural fit for grids. Nevergrad says PortfolioDiscreteOnePlusOne is excellent in discrete settings of mixed settings when high precision on parameters is not relevant. [Source](https://github.com/facebookresearch/nevergrad/blob/main/docs/optimization.rst). Its ML guide recommends it for mixed continuous and discrete hyperparameters when you have [a good initial guess](https://facebookresearch.github.io/nevergrad/machinelearning.html). Conditional settings need a design choice: mutate only active settings.
- **Evidence it learns:** Nevergrad's docs recommend it, but I found no benchmark numbers. Evidence is thin.
- **Rust:** no crate that I found. It is trivial to write.
- **Verdict: good fit.** It has tiny state, handles grids naturally, and is easy to make deterministic.

### Differential evolution (DE)
- **What it is:** a population of candidates, where each new candidate is built from differences between existing ones.
- **Cost and memory:** fixed population, so cost per pick is flat *(unverified)*.
- **Thousands of ideas with conditional grids:** it can handle both. You rely on rounding to the grid, and conditional settings need a masked genome *(unverified, my design suggestion)*. Nevergrad says TwoPointsDE is excellent in many cases, including very high num_workers. [Source](https://github.com/facebookresearch/nevergrad/blob/main/docs/optimization.rst). That is relevant to your 1,000 backtests per round. It also fits HEBO's argument that [evolutionary solvers naturally handle categorical and integer variables](https://arxiv.org/pdf/2012.03826).
- **Evidence it learns:** thin for your setting. I found no direct benchmark.
- **Rust:** yes. [fcmaes-core](https://docs.rs/fcmaes-core/latest/fcmaes_core/) has DE with ask/tell. [math-optimisation](https://docs.rs/math-optimisation/latest/math_audio_optimisation/) has DE with L-SHADE. The [optimizer crate](https://docs.rs/optimizer/latest/optimizer/) has a DE sampler.
- **Verdict: good fit.** It has fixed state and mature Rust code. The cost is population overhead on 10,000 ideas: with a population of 20, you hold 200,000 individuals.

### Particle swarm (PSO)
- **What it is:** candidates move through the space, pulled toward their own best and the swarm's best.
- **Cost and memory:** fixed state, like DE *(unverified)*.
- **Evidence:** I found nothing strong for discrete or conditional grids, and no good Rust crate.
- **Verdict: poor.** There is no advantage over DE and the evidence is thinner.

### Nevergrad portfolio (NGOpt / NgIohTuned)
- **What it is:** a meta-optimiser that picks an underlying algorithm from your budget, worker count and parametrisation.
- **Cost and memory:** it depends on which sub-algorithm it picks. I could not verify whether its internal archive of past candidates is bounded. I recall it stores every candidate *(unverified)*. Check this before relying on it.
- **Thousands of ideas with conditional grids:** its parametrisation supports choices and mixed variables. The docs describe NgIohTuned as a "meta"-optimizer which adapts to the provided settings. It does not natively model conditional settings across 10,000 ideas.
- **Evidence it learns:** the docs show recommendations, not benchmark numbers. Evidence is thin.
- **Rust:** none. It is Python.
- **Verdict: partial.** It is a good design reference for a portfolio of cheap mutation rates, but not usable directly.

### SMAC (random-forest surrogate)
- **What it is:** Bayesian optimisation using a random forest instead of a GP to predict which configurations will score well.
- **Cost and memory:** the paper says Random Forests scale well with the number of observations, as [summarised here](https://www.alphaxiv.org/abs/2109.09831). "Scale well" is not flat. The forest is still trained on the growing history, so it breaks your hard rule unless you cap the training set.
- **Thousands of ideas with conditional grids:** it has the best native conditional support of the group. SMAC3 supports multiple levels of conditionalities. [Source](https://www.cl.cam.ac.uk/~ey204/teaching/ACS/R244_2023_2024/papers/LINDAUER_JMLR_2022.pdf).
- **Evidence it learns:** it is established in AutoML, but I did not retrieve head-to-head numbers.
- **Rust:** none. It is Python.
- **Verdict: partial.** It is the right model for conditionals, but it violates flat cost as designed.

### HEBO
- **What it is:** Bayesian optimisation with a warped GP and evolutionary acquisition optimisation.
- **Cost and memory:** GP-based, so it grows with history. A GP is cubic in the number of observations (see Ax/BoTorch below).
- **Evidence it learns:** the strongest in this report. HEBO won the NeurIPS 2020 black-box optimisation competition. [Source](https://arxiv.org/pdf/2012.03826v1). That competition had small budgets, not millions of trials.
- **Conditional grids and Rust:** I found no conditional support. It is Python only.
- **Verdict: poor.** It breaks the hard rule and offers no conditional support.

### TuRBO
- **What it is:** Bayesian optimisation with several local GPs, each confined to a trust region that shrinks or grows with success.
- **Cost and memory:** the local models cap data per GP, so cost is more bounded than a global GP *(unverified in detail)*. It maintains m trust regions simultaneously, per [Eriksson et al.](https://proceedings.neurips.cc/paper/2019/file/6c990b7aca7bc7058f5e98ea909e924b-Paper.pdf).
- **Conditional grids and Rust:** continuous only in the paper, with no conditional support. No Rust implementation that I found.
- **Verdict: poor.** There is no discrete or conditional support, and GP fitting costs far more than a 10 ms backtest.

### Ax / BoTorch
- **What it is:** Meta's GP-based Bayesian optimisation stack.
- **Cost and memory:** an Ax tutorial says model fitting is O(n^3) with standard GP models, typically limited to a few hundred observations. [Source](https://indico.bnl.gov/event/16586/contributions/68649/attachments/43703/73634/2021010%20-%20AI4EIC%20workshop%20Ax%20BoTorch%20MOO%20tutorial.pdf).
- **Thousands of ideas with conditional grids:** BoTorch has [categorical and mixed-space GPs](https://github.com/meta-pytorch/botorch/blob/main/CHANGELOG.md). A conditional-kernel GP for hierarchical spaces appears in its latest changelog. A [2023 discussion](https://github.com/meta-pytorch/botorch/discussions/1835) noted that Ax flattens such spaces.
- **Rust:** none.
- **Verdict: poor.** A cubic GP over a growing history is incompatible with your hard rule.

### Hyperband / BOHB / ASHA
- **What it is:** a scheduler that starts many configurations on a cheap partial evaluation and promotes only the better ones to full evaluation. BOHB adds a model for choosing configurations.
- **Cost and memory:** I could not confirm ASHA's bookkeeping from sources. It keeps per-rung result lists that grow with configurations *(unverified)*. [ASHA paper](https://arxiv.org/pdf/1810.05934). BOHB's model is [TPE-like](https://arxiv.org/pdf/2003.05689) and grows with history.
- **Thousands of ideas with conditional grids:** these tools decide how much budget to spend on a config, not which config to try. That only helps if a backtest has a cheap partial version, for example a shorter date range. This is my own suggestion; I have no evidence it works for forex.
- **Evidence it learns:** in the ASHA paper's benchmarks, the methods comfortably beat random search. See [the paper](http://learningsys.org/nips18/assets/papers/41CameraReadySubmissionparallel.pdf).
- **Rust:** none that I found.
- **Verdict: poor** as a chooser. It could be a complement to cut backtest cost.

### Rust ecosystem summary
- **Mature:** [fcmaes-core](https://docs.rs/fcmaes-core/latest/fcmaes_core/) (DE, active CMA-ES, CR-FM-NES, BiteOpt, ask/tell).
- **Broader toolkits:** the [optimizer crate](https://docs.rs/optimizer/latest/optimizer/) has Optuna-like categorical parameters, journal-based persistence, and CMA-ES and DE samplers. [basin](https://github.com/jolars/basin) has CMA-ES and a steady-state genetic algorithm.
- **Not verified for any crate:** determinism under a fixed seed, serialising state for fast restarts, and per-idea scaling to 10,000 instances.

## Top 3 for your needs

1. **Per-idea (1+λ) / discrete (1+1) with portfolio mutation rates, re-implemented in Rust.** State is O(n) per idea and cost is history-independent. It handles grids and conditionals by mutating only active settings. Add a fixed-size already-tried filter. This follows Nevergrad's recommended pattern for mixed discrete spaces, but I found no benchmark numbers.
2. **Per-idea DE with a masked genome (fcmaes-core or your own).** The population is bounded and the Rust code is mature. It gives more exploration than (1+λ), at the cost of more memory per idea. Evidence on grids is thin.
3. **Capped CMA-ES with BIPOP restarts for ideas with mostly ordinal settings.** Cost is flat if the population is capped. Use it only where settings behave like ordered numbers, since categorical and conditional settings need extra handling. Consider SMAC-style random-forest guidance only if you cap its training set to a fixed-size window. Note that this breaks the "learns from all history" idea, and I found no evidence it works well that way.