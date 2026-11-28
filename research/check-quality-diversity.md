## Claim check

| # | Claim (short) | Cited source | Verdict | Grade | Note |
|---|---|---|---|---|---|
| 1 | MAP-Elites: one elite per cell, random occupied cell, mutate, replace if better | Mouret & Clune (arXiv 1504.04909) | PARTLY | A | The abstract has no procedure. CMA-MAE paper confirms "selecting occupied cells uniformly at random". |
| 2 | "Mouret & Clune state" the lookup is O(1) | Mouret & Clune | NOT SUPPORTED | A | The abstract has no complexity statement. O(1) for grids appears only in the alphaxiv CVT summary. |
| 3 | MAP-Elites memory = number of cells, independent of history | Mouret & Clune | PARTLY | A | Grid size grows as n^D, but history-independence is not stated in the abstract. |
| 4 | It beat grid search and random sampling | Mouret & Clune | PARTLY | A | The abstract says only "better overall solution than state-of-the-art search algorithms". |
| 5 | It is elitist by design and very noise-sensitive; deep-grid is the fix | Flageat & Cully | PARTLY | A | The abstract says QD is "very sensitive to uncertainty"; "elitist by design" is not stated. |
| 6 | `elites` v0.1.0 generic MAP-Elites crate, early-stage | crates.io | SUPPORTED | B | v0.1.0, 1 version, 374 SLoC. |
| 7 | `symbios-genetics` lists MAP-Elites, CVT-MAP-Elites, novelty search, SimpleGA, NSGA-II | crates.io | SUPPORTED | B | The README table lists all five. |
| 8 | `symbios-genetics` is early-stage | crates.io | PARTLY | B | v0.2.3, 8 versions, 2.1K SLoC; the page stresses reproducibility and seeds. |
| 9 | CVT-MAP-Elites has a fixed region count independent of descriptor dimension | Vassiliades et al. | SUPPORTED | A | "constant, pre-defined number of regions irrespective of the dimensionality". |
| 10 | Nearest-centroid lookup is O(log k) on average, O(k) worst case | Vassiliades et al. | PARTLY | A/C | Source says O(log k) with k-d trees, O(k) brute force. That is not average vs worst case. |
| 11 | The tessellation is a one-off cost | Vassiliades et al. | SUPPORTED | C | The alphaxiv summary calls it a "pre-computation step". |
| 12 | k=10,000 kept performance in the maze task up to 36 dimensions | alphaxiv summary | PARTLY | C | The 36D result is the hexapod task; the maze goes to 1000D. Task misattributed. |
| 13 | In the hexapod task k=100,000 was significantly worse, so more cells is not always better | Vassiliades et al. | NOT SUPPORTED | A | Not in the fetched text; the alphaxiv summary only mentions k=10,000. |
| 14 | pymap_elites is Python reference code, easy to re-implement | GitHub | SUPPORTED | B | "reference implementations… (1 page of code)". |
| 15 | CMA-ME = MAP-Elites archive + CMA-ES emitters | Fontaine et al. | SUPPORTED | A | "combines the archiving mechanisms of MAP-Elites with… CMA-ES". |
| 16 | CMA-ME more than doubles MAP-Elites' QD-score, plus Hearthstone gains | Fontaine et al. | PARTLY | A | The abstract says so, but CMA-MAE Table 1 has CMA-ME below MAP-Elites on 2 of 5 domains. |
| 17 | CMA-MAE fixes three CMA-ME limitations | CMA-MAE paper | SUPPORTED | A | "abandoning the objective… flat objectives… low-resolution archives". |
| 18 | Plain MAP-Elites gets worse as archive resolution rises | CMA-MAE paper | NOT SUPPORTED | A | The fetched text says only that resolution affects all QD algorithms. CMA-ME struggles at low resolution. |
| 19 | CMA-ME/MAE is designed for continuous spaces | Fontaine et al. | SUPPORTED | A | "complex continuous domains". |
| 20 | Pyribs implements CMA-ME/MAE | pyribs docs | SUPPORTED | B | Both are listed in the supported-algorithms table. |
| 21 | Novelty search = kNN distance to an archive of past behaviours | Lehman & Stanley | PARTLY | A | The fetched text is truncated before the method. The abstract confirms it ignores the objective. |
| 22 | The kNN cost grows with the archive, and capping is discussed | Lehman & Stanley | NOT SUPPORTED | A | Not in the fetched portion; the text cuts off in section 2.2. |
| 23 | Novelty search is strong on deceptive maze and robotics tasks | Lehman & Stanley | SUPPORTED | A | "maze navigation and biped walking… significantly outperforms objective-based search". |
| 24 | GA cost per pick is O(pop × genes); memory is the population | none | NO SOURCE | D | Flagged by the report as inference. |
| 25 | pymoo supports mixed variable types via per-variable operators | pymoo mixed-variable page | SOURCE UNREADABLE | D | Not fetched. The GitHub thread mentions a "Mask" mixed example. |
| 26 | A pymoo maintainer recommends writing your own sampling/crossover/mutation | pymoo discussion #254 | SUPPORTED | C | "you define your own operators (sampling, crossover, mutation)". The context is VRP, not conditional variables. |
| 27 | StrategyQuant docs: genetic mode can hit dead ends, is population-limited, is more overfit-prone | SQ docs | SUPPORTED | B | The Cons list includes all three. |
| 28 | SQ docs say genetic "may beat random" | SQ docs | SUPPORTED | B | "in theory it should lead to strategies better than the initial random generation". |
| 29 | SQ offers random and genetic generation and keeps top results in a Databank | how-to-create page | SOURCE UNREADABLE | D | Not fetched. The build-modes doc and blog do support it. |
| 30 | SQ example: 200 strategies, 30 generations, restart; databank 2,000 | SQ blog | SUPPORTED | C | "population of 200… 30 generations… start again from scratch… Databank 2000". |
| 31 | Vendor says random generation is less prone to overfitting | SQ docs | SUPPORTED | B | "less prone to overfitting". |
| 32 | A forum post claims 99.9% of strategies are overfitted | SQ forum | SUPPORTED | C | "99.9% of all generated strategies are overfitted". |
| 33 | Vectorial GP paper used populations of 3,000 and randomised training windows | arXiv 2504.05418 | NOT SUPPORTED | A | The abstract has neither detail. It says strongly-typed VGP is "always among the best". |
| 34 | SQ is closed-source commercial software with no Rust version | SQ pages | PARTLY | C | Commercial pricing is visible. "Closed-source" is not stated. |
| 35 | Pyribs BanditScheduler (Cully 2021) uses a bandit to pick emitters | pyribs docs | PARTLY | B | The table lists BanditScheduler for Multi-Emitter MAP-Elites; its mechanism is not described. |
| 36 | Island models: no source; the report marks this as inference | none | NO SOURCE | D | Honest flag, but the forum thread does mention "10 islands of 100 strategies". |
| 37 | Bandit cost is O(arms); a Bloom filter avoids repeats | none | NO SOURCE | D | Flagged as inference. |
| 38 | Most QD methods pick parents at random and do not model promising settings | CMA-MAE paper | PARTLY | A | MAP-Elites picks uniformly, but CMA-ME/MAE adapt a search distribution. "Most" is overgeneralised. |
| 39 | MAP-Elites is deterministic with a seeded RNG | none | PARTLY | C | Only `symbios-genetics` shows seeds. Nothing is shown for `elites`. |

## Corrections

- **Mis-attributed complexity.** The O(1) lookup is credited to Mouret & Clune, but only their abstract was fetched. The O(log k) vs O(k) split is k-d tree vs brute force, not average vs worst case. Top-3 pick 2 relies on the k-d tree case.
- **Wrong task.** "k=10,000 up to 36 dimensions" is the hexapod result, not the maze.
- **Unsupported.** Three claims are not in any fetched text:
  - the hexapod k=100,000 degradation;
  - MAP-Elites degrading as archive resolution rises;
  - the vectorial GP population of 3,000 with randomised windows.
- **CMA-ME "more than doubles" is overstated.** The CMA-MAE Table 1 shows CMA-ME below MAP-Elites on LP sphere (36.50 vs 41.64) and LP plateau (34.54 vs 47.07).
- **Novelty-search cost claims** come from the sections of Lehman & Stanley that were not fetched.
- **Forum evidence is split.** One user says genetic finds better strategies, and another reports random→genetic with 10 islands. The report cites only the "99.9% overfitted" line.
- **Missed relevant item.** The pyribs table lists BOP-Elites, a Bayesian-optimisation emitter with a GridArchive. It addresses the "learns which settings are promising" gap more directly than the bandit idea.
- **Evidence strength.** All complexity and cost claims for GA, bandit, island and Bloom-filter ideas are unsourced inference. The report flags this correctly.
- **Dishonest-looking but fine.** The report's "no source" caveats are accurate, but its verdicts such as "poor" and "good fit" are opinion, not evidence.

## Key measured numbers

- **CMA-MAE paper, Table 1** (mean QD-score / coverage after 10,000 iterations):

  | Domain | MAP-Elites | CMA-ME | CMA-MAE |
  |---|---|---|---|
  | LP sphere | 41.64 / 50.80% | 36.50 / 42.82% | 64.86 / 83.31% |
  | LP Rastrigin | 31.43 / 47.88% | 38.02 / 53.09% | 52.65 / 80.46% |
  | LP plateau | 47.07 / 47.07% | 34.54 / 34.54% | 79.27 / 79.29% |
  | Arm repertoire | 71.40 / 74.09% | 75.82 / 75.89% | 79.03 / 79.24% |
  | LSI (StyleGAN) | 12.85 / 19.42% | 14.00 / 19.57% | 17.67 / 25.08% |

  MAP-Elites (line) scored 49.07, 38.29, 52.20, 74.55 and 14.40 QD-score on these five domains.
- **CMA-MAE paper, DQD table:** CMA-MAEGA reaches 79.27 vs 75.21 for CMA-MEGA on arm repertoire. Both reach 100% coverage on the linear-projection domains.
- **CMA-MAE paper:** CMA-ME and CMA-MAE were excluded from the 9216-dimensional StyleGAN2 domain because the covariance matrix was too large.
- **Fontaine et al. abstract:** CMA-ME "more than doubles" MAP-Elites' performance on standard QD metrics. No per-benchmark figures were fetched.
- **CVT-MAP-Elites (alphaxiv secondary summary):**
  - k=10,000 holds performance up to 36D in the hexapod task.
  - MAP-Elites collapses from 6D to 24D.
  - Standard MAP-Elites cannot run the 1000D maze descriptor, while CVT fills its archive.
  - Lookup is O(1) for a grid, O(log k) with k-d trees, O(k) brute force.
- **pymap_elites defaults:** `n_niches=10000` in the example, `cvt_samples=25000`, `batch_size=100`.
- **Flageat & Cully abstract:** Deep-Grid is "significantly more resilient to noise on behavioural descriptors" and "more sample-efficient". No numbers were fetched.
- **Lehman & Stanley abstract:** novelty search "significantly outperforms" objective search on the maze and biped tasks, with no numbers in the fetched text.
- **StrategyQuant blog:**
  - A population of 200 runs for 30 generations, then restarts.
  - The databank holds 2,000 strategies.
  - The first OOS filter cuts about 2,000 to about 1,500, and the later filters leave 5–15.
- **StrategyQuant forum:**
  - One user reports about 1 day on 32 threads for 1,000 viable random strategies.
  - Genetic from scratch: 200 strategies × 20 generations = about 4,000 backtests.
- **Rust crates:** `elites` has 374 SLoC and 1 version; `symbios-genetics` has 2.1K SLoC, 8 versions and 4,603 downloads.
- **Not supported by any source:** per-trial cost measurements, scaling to 10,000 ideas with conditional settings, QD vs Bayesian tuning on forex, and island-model or bandit-scheduler learning quality.