## Claim table

| Claim | Cited source | Verdict | Grade | Note |
|---|---|---|---|---|
| Per-trial complexity: Random O(d), TPE O(d·n·log n), GP O(n³), CMA-ES O(d³), NSGA-II/III O(m·p²), QMC and Grid O(d·n) | Optuna sampler docs | SUPPORTED | B | Table row: "O(d) O(dn log n) O(n^3) O(d^3) O(mp^2) … O(dn)" |
| Random's true cost is O(d+n), because the table omits the O(n) cost of collecting completed trials | Optuna sampler docs | SUPPORTED | B | "actual time complexity of RandomSampler is O(d+n+d) = O(d+n)" |
| Recommended budgets: TPE 100–1,000, GP up to about 500, CMA-ES 1,000–10,000; "nothing covers 10^6 or more" | Optuna sampler docs | PARTLY | B | Budget numbers are right, but Random, QMC and AutoSampler say "as many as one likes" |
| No published measurement at 10^5–10^7 trials; largest figures are a few thousand | none (absence claim) | PARTLY | D | Cited sources include a 50,000-trial RDB benchmark and 10,000-trial caps, though not for learning samplers at scale |
| #6777: first 250 trials took 15 s, last 250 of 1,000 took about 42 s | GitHub #6777 | SUPPORTED | C | "first 250 trials take 15 s, the last 250 of 1000 take about 42 s" |
| #6777: memory about 16 KB per trial, near-linear | GitHub #6777 | SUPPORTED | C | "41 MB … to 66 MB at 1500 trials (about 16 KB per trial)". One user, different config from the timing test |
| #6777 cause: every sampling call re-reads all trials and refits the Parzen estimators | GitHub #6777 | PARTLY | C | Commenter says so. Another commenter: "I don't see a sampler-owned trial-history collection". Unresolved |
| Blog: 1.5 h per 100 trials after 2,000 finished; about 1,800 marked FAIL cut it to 20–30 min; still 20–30 min at about 9,000 | Medium (Molek) | SUPPORTED | C | Figures match. The blog's code is 2-objective TPE, which is a confound; "old Optuna version" is not stated |
| Slowdown is driven by the count of COMPLETE trials | Medium (Molek) | PARTLY | C | Blog asserts "only gets slower for successfully finished trials"; no controlled test |
| Extrapolation: 10^6 trials gives per-pick cost orders of magnitude above 10–250 ms, and about 16 GB memory | #6777 (extrapolation) | PARTLY | D | Arithmetic is fine. At n≈1,000 the measured cost is already about 170 ms/trial. Nothing is measured beyond 1,500 trials |
| GPSampler is O(N³) per trial (4.4) | Optuna 4.4 blog | SUPPORTED | C | "both GPSampler and BoTorchSampler require O(N³) computation time per trial" |
| GP about 60× faster v4.4→v4.6 | nabenabe0928 issue | SUPPORTED | C | "GPSampler in v4.6.0 is 60 times faster than that in v4.4.0" |
| The GP speedups are constant-factor | nabenabe0928 issue; 4.6 blog | PARTLY | C | Sources never say "constant factor". Part of the 60× is a SciPy/Ubuntu bug fix |
| Multi-objective TPE about 300× faster in v4.0 (200 trials, 3 objectives: about 3 s vs about 1,000 s) | Medium (4.0 speedup) | SUPPORTED | C | "about 3 seconds while it took about 1,000 seconds … 300 times faster" |
| Before the fix, TPE was "basically impossible" past hundreds of trials | Medium (4.0 speedup) | SUPPORTED | C | Quote matches the source |
| The v4.0 fixes were constant-factor or algorithmic, not a flat-cost design | Medium (4.0 speedup) | SUPPORTED | C | "constant factors and the order of the time complexity" |
| CMA-ES #798: sampler re-reports all trials to `cma` each trial; slow at thousands of trials | GitHub #798 | SUPPORTED | C | Motivation text matches |
| "I did not confirm whether it has been fixed" | GitHub #798 | PARTLY | C | Source shows it closed via #920, with 1000/100 trials dropping from 37m41s to 5.6 s |
| RDBStorage optimised in 4.1 for tens of thousands of trials, tested up to 50,000; `get_all_trials` is the hot call | Medium (RDB storage) | SUPPORTED | C | Trial counts 1,000/10,000/50,000, "up to 63%" faster. `get_all_trials` called "most" and a bottleneck |
| JournalStorage keeps an in-memory snapshot of the whole database | Medium (JournalStorage, 2022) | SUPPORTED | C | "keeps a snapshot of the database in-memory" |
| So the framework holds O(n) state and a flat chooser cannot live inside Optuna's study/trial model | #6777; Medium (JournalStorage) | PARTLY | C | Journal snapshot is O(n). Thread notes Rustuna's DISCARD_TRIALS path and OptunaHub custom samplers as bounding options |
| AutoSampler picks GP only for small numeric non-conditional problems; TPE for categorical or conditional | Discussion #5747 | SUPPORTED | C | TPE for "categorical or conditional"; GP when "few trials completed". It also switches to CMA-ES after 250 trials |
| "Your problem would get TPE and inherits TPE's growth" | Discussion #5747 | PARTLY | D | Inference from the selection rules; no measurement of AutoSampler at scale |
| Optuna paper: TPE+CMA-ES rarely worse than random (1/56 cases) | arXiv 1907.10902 | SOURCE UNREADABLE | A | Fetched page is abstract only; no "56" or comparison to random |
| `parzen`: performance preset's "estimator memory and update work do not grow with completed trials" | parzen README | SUPPORTED | C | README sentence matches. It continues "Raw trial history remains complete and grows linearly" |
| "I could not read the full text of the flat-memory claim" | parzen README | NOT SUPPORTED | C | The README text is fully readable, and includes the raw-history caveat the report omits |
| `parzen`: `optuna_compatible` preset uses full history | parzen README | SUPPORTED | C | "uses exact full history" |
| `parzen`: conditional/grouped, categorical, integer; MSRV 1.89; deterministic for fixed seed, config and order | parzen README | SUPPORTED | C | "MSRV: Rust 1.89"; "deterministic for a fixed seed, configuration, search space, observation order" |
| `parzen`: no published learning evidence | parzen README | PARTLY | C | Repo has `comparison-benchmarks` and `benches` folders; the report did not inspect them |
| `tpe` crate: v0.3.1 Apr 2026; earlier releases 2020–2022 | lib.rs | SUPPORTED | C | "0.3.1 Apr 23, 2026 … 0.2.0 Jan 10, 2022 … 0.1.0 Sep 27, 2020" |
| `tpe` crate: per-parameter, `ask`/`tell`, univariate; author "sile" | lib.rs | PARTLY | C | Ask/tell and per-parameter optimizer confirmed. Author is not on the page |
| `tpe` stores all observations, O(n) | none (labelled inference) | NO SOURCE | D | Report marks it "my inference" |
| `cmaes` crate: v0.2.2, single author; claims good on noisy, non-convex problems | crates.io cmaes | SUPPORTED | C | "performs well on high-dimension, non-linear, non-convex, ill-conditioned, and/or noisy problems" |
| `cmaes` O(d²) state, flat in history | none (CMA-ES design) | NO SOURCE | D | Report says "not measured here"; no source supplied |
| `haru_cmaes` and `cmaes-lbfgsb` v0.1.0 exist | docs.rs; crates.io | SUPPORTED | C | haru_cmaes 2.0.1; cmaes-lbfgsb v0.1.0 |
| `egobox`: mixed integer and categorical variables | crates.io egobox-ego | PARTLY | C | Source says "Mixed integer optimization available through continuous relaxation"; categorical is not mentioned |
| `egobox`: v0.42.0, research-grade, citable paper | crates.io egobox-ego | NOT SUPPORTED | C | Page shows v0.44.0; no paper mentioned |
| `hyperopt-rs`: Optuna-shaped facade that wraps the `tpe` crate | docs.rs hyperopt-rs | NOT SUPPORTED | C | Optuna-shaped facade confirmed; dependencies are hyperopt-core/-samplers/-storage, no `tpe` crate |
| `argmin`: solver toolkit, not an ask/tell chooser | none | NO SOURCE | D | "Not searched … from memory" |
| "No library documents flat ask/tell cost while keeping full history" | none (absence claim) | NOT SUPPORTED | C | `parzen` README documents flat estimator and update work while "Raw trial history remains complete" |
| CMA-ES state is mean, step size and d×d covariance, so naturally flat | none | NO SOURCE | D | General knowledge; no cited source |
| Bandits: O(1) update/pick, or O(log n) with a heap | none | NO SOURCE | D | Report says "not searched here" |
| GP is "not meant for conditional spaces"; AutoSampler hands conditional problems to TPE | Optuna sampler docs; Discussion #5747 | SUPPORTED | B | Docs mark GP conditional as ▲ "Works, but inefficiently" |
| NSGA-II is "flat in n in principle" | Optuna sampler docs | PARTLY | B | Docs note the omitted "O(n) to collect completed trials" applies to every sampler |
| TPE handles conditional spaces | Optuna sampler docs | SUPPORTED | B | ✓ for conditional search space, via the `group` option |

## Corrections

1. **`parzen` README is fully readable.** The report says it could not read the flat-memory claim, but the claim is in the README. The same README says "Raw trial history remains complete and grows linearly". Total memory is therefore not flat, only the estimator state is. The report's pick of `parzen` as flat-memory needs that caveat.
2. **"No library documents flat cost while keeping full history" is contradicted** by `parzen`'s own README, which documents flat estimator and update work alongside complete raw history. Sampling cost is not separately stated.
3. **`hyperopt-rs` does not visibly wrap the `tpe` crate.** The docs show its own core, samplers, pruners and storage crates. It also ships a `CmaEs` sampler, `GridSampler` and `SqliteStorage`, so "As the `tpe` crate" and "Poor" rest on an unsupported premise.
4. **`egobox` details are stale or unsupported.** The version is 0.44.0, not 0.42.0. Only mixed-integer via continuous relaxation is documented, not categorical. No citable paper appears in the source.
5. **CMA-ES #798 is closed.** The source shows it closed by #920. In that table, c-bata's `cmaes` library took 13m35s for 1000 trials/100 params versus 37m41s for Optuna's pycma sampler. Whether per-trial cost is flat is still unproven.
6. **"Largest figures are a few thousand trials" is understated.** Cited sources include a 50,000-trial RDB benchmark (RandomSampler), runs capped at 10,000 trials or 1 hour (multi-objective TPE), and a blog at about 9,000 trials. None of these measures a learning sampler's cost at scale.
7. **"Nothing in Optuna's recommendations covers 10^6+" is overstated.** Random, QMC and AutoSampler are listed as "as many as one likes".
8. **The #6777 cause is contested.** One commenter says the sampler holds no history, and the RandomSampler control stayed flat. The report presents the "re-reads and refits" cause as settled. The 16 KB figure comes from a different config (36-parameter multivariate, 1,500 trials) than the timing figures (plain defaults, 1,000 trials).
9. **The blog evidence is confounded.** The blog tunes 2 objectives with multivariate TPE, which was slow before v4.0, and the Optuna version is not stated. The "COMPLETE count drives it" conclusion is the blog author's assertion, not a controlled test.
10. **The GP 60× speedup is not simply "constant-factor".** The source attributes v4.4's slowness partly to a SciPy L-BFGS-B bug on Ubuntu. O(N³) is unchanged.
11. **"A flat chooser cannot live inside Optuna's study/trial model" is overstated.** The #6777 thread notes Rustuna's trial-discard path and OptunaHub custom samplers as options for bounding history. The Journal snapshot evidence is a 2022 blog.
12. **AutoSampler switches to CMA-ES** (not TPE) for unconstrained numeric problems past 250 trials. This doesn't affect the report's problem but the description is incomplete.
13. **The "1/56" Optuna paper figure is unverified.** Only the abstract was fetched.
14. **Unsourced items:** `argmin`, CMA-ES flat state, the bandit costs, `tpe` O(n) storage, and the `tpe` author attribution have no source in the set.

## Key measured numbers

| Result | Source |
|---|---|
| Plain TPE, trivial objective: first 250 trials 15 s, last 250 of 1,000 about 42 s (≈60 ms vs ≈170 ms per trial). Memory 41→61 MB over 1,000 trials | GitHub #6777 (single-user repro) |
| TPE (multivariate, constant_liar, 36 float params): 41→66 MB over 1,500 trials (≈16 KB/trial). RandomSampler control stays flat | GitHub #6777 |
| 1.5 h per 100 trials after 2,000 finished; 20–30 min per 100 after about 1,800 were marked FAIL; still 20–30 min at about 9,000 trials | Medium (Molek), 2-objective TPE |
| Multi-objective TPE, 200 trials, 3 objectives: about 3 s (v4.0) vs about 1,000 s (v3.6.1), 300× | Medium (v4.0 speedup) |
| Tri-objective TPE at 1,000 trials: about 100 s on v4.0; v3.6.1 predicted at over a year (regression extrapolation). 2D space, 3 seeds, 10,000-trial/1-hour cap | Medium (v4.0 speedup) |
| GPSampler: v4.6 about 60× faster than v4.4 (BBOB f15, 10D, 300 trials, 3 seeds) | nabenabe0928 issue |
| GPSampler: about 8× faster than v4.5 (10D Rastrigin, 3 seeds) | Optuna 4.6 blog |
| GP O(N³) per trial; 4.4 benchmark used 200 trials; BoTorchSampler hit the 8-hour limit | Optuna 4.4 blog |
| RDBStorage v4.1 vs v4.0: up to 63% faster at 1,000/10,000/50,000 trials (RandomSampler, MySQL 8.0) | Medium (RDB storage) |
| CMA-ES sampling (trials/params): pycma-based sampler 6.0 s, 4m52s, 37m41s at 100/10, 500/50, 1000/100; `cmaes` library 1.3 s, 1m33s, 13m35s; with ensure_constant_search_space=True 0.68 s, 1.75 s, 5.6 s | GitHub #798 |
| AutoSampler: GP below 250 completed trials; CMA-ES at 250 or more (numeric, unconstrained); TPE for categorical, conditional or constrained (at that time) | Discussion #5747 |
| File locking, 10 processes, 1,000 writes: symlink 0.318 s, open 3.5 s, link over 10 s (not used in the report) | Medium (JournalStorage) |
| Optuna docs complexity table and budgets (see first two rows of the claim table) | Optuna sampler docs |
| `parzen`: gamma = min(ceil(0.1·n), 25); estimator memory bounded, raw history linear; no throughput numbers in the README | parzen README |

No source measures any sampler's per-pick cost or memory at 10^5–10^7 trials. All scaling beyond 50,000 trials, and all learning-quality claims for the Rust crates, remain unmeasured.