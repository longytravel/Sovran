# Chooser options: is there something better than Optuna?

## 1. The short answer

Yes, but not as a ready-made product. None of the tools in the five reports handles 10,000 ideas with conditional settings at our volume. Optuna cannot meet our hard rule: every one of its samplers, and its storage, reads or holds the full history. In one measurement, its TPE method slowed down noticeably within just 1,000 trials.

A better fit is a small two-layer chooser that we write ourselves in Rust:

- **Layer 1:** a "bandit" decides which idea gets the next test. It shares what it learns across ideas that use the same parts.
- **Layer 2:** a tiny fixed-size searcher inside each idea tweaks settings around the best found so far, and checks that it never repeats a test.

Each piece keeps a fixed amount of memory per idea, so cost stays flat for the life of the run.

**Caveat:** none of these methods has been tested on forex search or at our scale. They must prove themselves on a test landscape (section 5) before we commit.

## 2. Ranked options

| # | Option | What it is | Flat as history grows? | Thousands of ideas? | Evidence it learns | Rust-ready? | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | Hierarchical Thompson sampling | Keeps a small score summary per idea and per shared part (pair, entry, exit, filter). Gives the next test to the idea with the highest "lucky draw" | Yes | Yes. New ideas inherit guesses from their parts | Strong general bandit record. Its paper shows gains over the plain version. None in trading | Write ourselves (small). One very new crate | **Use to pick ideas** |
| 2 | Mutate-around-the-best ("1+1") | Keep the best settings, change a few, keep the change if it scores better | Yes | Yes, one small state per idea. Handles grids and conditional settings naturally | Recommended by Nevergrad's docs for mixed grids. No benchmark numbers | Write ourselves (trivial) | **Use to tune settings** |
| 3 | Subsampled greedy | Look at a random handful of options and play the best-scoring one | Yes | Yes, via win tallies per setting value | Proven optimal-rate in theory and beat rivals in simulation. Not our domain | Write ourselves | **Pair with #2** |
| 4 | Differential evolution | A small population; new candidates are built from differences between members | Yes | Per idea, with grid rounding (method unverified) | Thin for grids | Yes, mature crates | Backup for #2 |
| 5 | Bounded TPE (`parzen` crate) | Optuna's method with capped memory | Partly. Claimed in its README, unverified | Claims conditional support. Untested at scale | None published | Yes, but new | Worth one benchmark |
| 6 | MAP-Elites + bandit | An archive of the best result per niche (for example, per idea) | Yes | Yes, with custom work | Beat grid and random search in robotics. Easily fooled by noisy scores | Early crates | Borrow the archive idea |
| 7 | CMA-ES | Moves a "search cloud" toward good points | Yes | No grids, categories or conditional settings | Long established. Not proven on grids | Yes, several crates | Optional refiner for numeric settings only |
| — | Optuna TPE (today) | Models past trials as "good" versus "bad" | No | Handles conditional settings. A 10,000-way idea choice is probably weak (uncertain) | Good at small budgets | No | **Replace** |

**Ruled out:**
- **Gaussian-process methods (HEBO, Ax/BoTorch, egobox):** cost grows with the cube of history.
- **SMAC:** cost grows unless its history is capped.
- **Hyperband and BOHB:** Hyperband needs a cheap partial backtest, and BOHB's cost grows like TPE's.
- **Racing (irace) and pure novelty search:** poor fit for one-shot backtests across thousands of ideas.
- **Retail GA tools (MT5, StrategyQuant, NinjaTrader):** they optimise one strategy at a time, and their only evidence is vendor claims.

## 3. Best combination

1. **Which idea:** hierarchical Thompson sampling, with old results slowly fading, because an idea's prospects change as its settings improve. Reward each test with a simple yes/no: "did this beat a running high bar, such as the top 5% of all scores?" That works the same for Sharpe, profit or R². This reward design is a suggestion from the reports and is untested.
2. **Which settings:** inside each idea, mutate-around-the-best. Change only the settings that exist for that idea's parts, guided by subsampled-greedy tallies of which setting values tend to win.
3. **No repeats:** keep a per-idea record of tried grid points. Its size is bounded by the grid, not by history. Alternatively, use a seeded shuffle order through the grid, which needs no storage at all. Very large grids may need a compact filter that occasionally skips an untried point.
4. **Honesty check:** keep running counts for the "Deflated Sharpe Ratio". With 50–150 million tests, luck alone will produce impressive Sharpes, so winners must clear a luck-adjusted bar, not zero. This is inference from the reports.

**Why this combination:**
- Every piece is flat and fast.
- New ideas start with sensible guesses borrowed from their parts.
- Picks are repeatable given a fixed seed and a fixed update order.
- A restart just loads a fixed-size snapshot.
- There is no outside dependency.
- The best available evidence (bandit theory and Bayati et al.) favours exactly these simple rules, although none of it comes from trading.

## 4. Versus the "fixed card per idea" design

The card (keep the 32 best results per idea, running counts, small tweaks around the best, 10% exploration) is already flat. It stores 10,000 × 32 = 320,000 results however long the run lasts. It is essentially options 2 and 6.

| Option | Relation to the card | What it adds |
|---|---|---|
| Hierarchical Thompson | Sits on top and uses the card's counts | Shares learning across ideas with the same parts. New ideas don't start cold. Exploration adjusts itself instead of a fixed 10% |
| Mutate-around-best | Is the card's "small tweaks" | 32 starting points instead of 1 gives more variety |
| Subsampled greedy | Fits inside the card's counts | Win tallies per setting value. Theory hints that heavy forced exploration may be unnecessary when there are many choices. Unproven for us, so keep the 10% until tested |
| Differential evolution | Uses the 32 as its population | Bolder jumps than small tweaks |
| Bounded TPE | Could model just the card's 32 | Smarter proposals, but it is unclear whether they beat simple tweaks |
| MAP-Elites | The card is MAP-Elites with 32 results per cell | A warning: keep-the-best designs get fooled by lucky scores. Consider re-checking winners on other data periods |
| CMA-ES | Could refine around the card's best | Only works for ordered numeric settings |

The card as described has three gaps:
- No smart rule for dividing tests between ideas.
- No repeat check.
- A fixed exploration rate that cannot adapt.

The section 3 combination is effectively the card plus those three fixes.

## 5. What to test first

**The test landscape.** Build a fake landscape where scores are instant and the right answers are known:
- About 10,000 fake ideas, each with 2–10 conditional grid settings. Start with 1,000 for speed.
- Planted good answers: a few strong ideas with narrow peaks, some ideas with several peaks, and near-copy decoys, all with added noise.
- Some strong ideas that only join mid-run.
- The same test budget and the same idea-arrival schedule for every chooser.

**Contenders:**
- Matched random picking, both with and without repeat avoidance.
- The fixed card on its own.
- The card plus hierarchical Thompson sampling.
- The card plus subsampled greedy.
- Differential evolution.
- Bounded TPE.
- Optuna at small scale, for reference.

**What to measure**, over at least 20 seeds:
1. Tests needed to find each planted best, and the share of tests spent on the planted ideas.
2. The rate of repeats and near-copies.
3. Whether it is still exploring late: does it find the late-joining good ideas?
4. Cost per pick and memory at 1 thousand, 1 million and 10 million picks. Both must stay flat.
5. Practical checks: the same seed gives identical picks, restarts are fast, and switching the scoring rule works.

**Decision rule.** Adopt the simplest design that clearly beats matched random picking on measures 1–3 and passes 4–5.

**Order of work:**
1. Build the random baseline first.
2. Test the card on its own.
3. Add one upgrade at a time, so we can see what each upgrade actually buys.

(Research spend: $5.51)
