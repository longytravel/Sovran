# Design Brief: A Forex Strategy Search and a Demo Trading Robot

## One-screen summary

**Mission.** Build one forex system that:
- runs a fast strategy search;
- keeps learning, with memory and disk flat at any size;
- trades its results on a small server exactly as its backtester says.

**The first rule: one system.** Every part is written once. That one copy runs in the backtester, the search and the robot. Never two copies. Every backtest can trade live.

**Prove the four core numbers first (rule 18).** Phase 1 builds only the search core at real scale and proves speed, memory, learning and storage stay under control together. Everything else (robot, broker failures, limits, data upkeep, views) is designed now and built only after Phase 1 passes. Edge cases are parked.

**The scoring rule is a choice.** As in MetaTrader 5, the owner picks what to optimise for: net profit, Sharpe, balance, or a custom rule such as a straight equity curve (high R²).
- **Default:** Sharpe, with a floor of 50 trades a year and partial credit below it.
- Switching between rules that use each backtest's kept summary re-ranks past results with no backtest re-run and loses no learning. Other rules may need re-runs. Each re-run is counted and reported separately from chooser repeats (rule 5).

**Two levels for every target.**
- **Must** is realistic. The build fails without it.
- **Stretch** is ambitious. It is what a great design hits.

Section 6 holds the one full target table. If anything here differs from it, section 6 wins.

**The four core numbers.** A **round** means any 1,000 consecutive completed backtests. It is a unit for measuring only. All times are whole-round wall-clock times.

| Core number | Must | Stretch |
|---|---|---|
| Seconds a round, every round, a restart round included | Under 120 s | Under 30 s |
| Memory, real use, all processes at once | Under 6 GB at every moment; growth at most 50 MB per 1,000 rounds | Under 3 GB; no measurable growth |
| Disk on the main machine | Under 5 MB a round; never over 200 GB | Under 1 MB a round |
| Learning (old score rule, 847-idea world, about 101,000 tests, 5 seeds) | On 4 of 5 seeds: best ≥ 1.80 and at least 2 ideas ≥ 1.5; beats matched random picking | The same within 50,000 tests |

**Robot headlines.**

| Target | Must | Stretch |
|---|---|---|
| Replay on the same prices | 100% equal to the backtester | 100% |
| Real demo fills, late trades counted | ≥ 98%, with zero robot-decision misses; ≥ 99% among trades the robot was on time for | ≥ 99.5% |
| Late bars | Under 0.1% overall; at most 1 late bar per idea on timeframes with under 1,000 closes | Under 0.01% overall; 0 late bars on timeframes with under 1,000 closes |
| Ideas on a 4 GB, 2-vCPU Windows server, Windows and MetaTrader included, 30 days, no human help | 114 | 300 |

**Realism.**
- The first build step measures the real cost of one backtest (light and heavy, one-minute ideas included) and the flat round time. Nothing else is built before it.
- A stretch target may be argued down with that evidence.
- A must target changes only with the owner's yes.

**Scale.** The search must meet its time, memory and disk targets at the following scale. Section 6 specifies the learning workloads.
- 20,000+ rounds;
- 50 million stored test results;
- 10,000+ ideas;
- 300+ parts;
- 28 pairs.

**What to send back.** A design, not code. Section 8 lists what it must contain.

## Terms used in this brief

- **Part:** one building block. The kinds are entry, exit, filter, trade management, sizing, cost and scoring rule.
- **Idea:** a combination of parts on one pair and one timeframe, with the settings to search.
  - How the search groups its candidates is up to the design.
  - The old world had about 847 ideas: one entry on one of 7 pairs and one of five timeframes.
- **Round:** any 1,000 consecutive completed backtests. It is a unit for measuring only. A design may batch or run continuously.
- **Restart round:** the first 1,000 backtests after the program starts again, timed from the moment it starts.
- **Life:** one long, continuous search run that keeps all its learning.
- **Depth:** how many rounds a life has completed.
- **Seed:** the random starting number of a run.
- **Good result:** a score at or above the chosen rule's "good" line on the practice years.
  - Under the old score rule, the line was 1.3.
  - Each scoring rule sets its own line before the run.
- **Matched random picking:** the same number of tests, chosen at random from the same eligible settings.
- **Later-year check:** a test on years the search never saw. Nothing counts until it passes.
- **Luck line:** the bar a result must clear. It rises with every test and every look counted, so luck is not mistaken for skill.
- **Made-up test scores:** scores planted by a test kit to check learning. They are not real results.

## 1. Mission

Build a forex strategy search that is fast and keeps learning. Memory and disk must stay flat however long it runs and however big it grows.

In the owner's words: "we do thousands of tests, fast and we keep learning."

Build, as part of the same system, a light and steady robot. It trades the search's results on a MetaTrader 5 demo account. It must "start, manage and close trades and also make sure they match our backtester."

## 2. What the system does (the job, not the design)

**Search**
- It runs backtests with no end date.
- The owner expects lives to go "multiples higher" than 4,000 rounds.

**Learn**
- It uses everything tested so far to choose what to test next.
- The choosing is maths-based and automatic. No human approves a menu.
- New parts join a running life by themselves, with no restart. This is the owner's stated end state.

**Grade honestly**
- Every test and every look counts toward the luck line.
- Nothing counts until the later-year check passes.

**Trade**
- It deploys chosen ideas to a MetaTrader 5 demo account.
- Which ideas go to demo is a setting the owner chooses. Examples: the top N under the chosen score, or a spread of different families.
- It opens, manages and closes trades, and matches the backtester.

**Show learning**
- The owner judges learning by a picture. As in MetaTrader 5's optimiser, "the green dots get higher and more concentrated as we move to the right."
- Caution: a search that never repeats a test will lift its cloud of results. It may not squeeze them to the top the way a genetic optimiser does.
- Say plainly what the picture will and will not show.

## 3. What already exists, and what the team will be given

### Trusted behaviour to reproduce

**Parts**
- Same settings on the same prices must give the same trades and scores as the reference pack (input 2 below).
- The live inventory test counted 76 parts.
- In September 2026, live trading accepted only 6 of 19 higher-timeframe entries and 3 of 14 exits. The new system must accept all of them.

**The cost model**
- It is written as: 0.3 spread / 0.7 round-trip commission / 0.1 + 0.3 + 0.0 slippage.
- The $7 round-trip commission converts into each pair's own pips. USD-quoted pairs stay exactly 0.7.
- Spread comes from each archive's real per-bar column where present.
- The flat 0.3 spread is used only when a bar has no real spread.

**Zero spreads**
- In the search archives, a spread of 0 means "missing". This is deliberate: the archives write 0 when the ask price is absent.
- On bars recorded from the broker, a 0 spread is real and must be charged as 0.
- Treating a real 0 as missing caused false stop-outs live.

**Two price feeds**
- The search scores on Dukascopy archives. The robot trades on ICMarkets bars.
- On 2–24 November, 114 ideas were run on both feeds, about 36,000 trades. These are a helper's numbers and were not re-checked:
  - 15-minute and slower ideas made the same trade 97% of the time;
  - one-minute ideas made the same trade only 74% of the time;
  - the mean money gap was 0.04 pip a trade.
- EURJPY's spread scale looks about 15% low.
- The rollover-hour cost table under-charges USDJPY by about 23% and EURJPY by about 17%.
- Do not rank a one-minute idea on gaps under about 0.2 pip a trade, or on a handful of trades.
- Changing archive spread scales or the rollover table is a cost-policy change. It needs the owner's yes first.

**Data**
- Price history in the archives ends on 2026-07-31. The daily top-up has stopped.
- The spread scale was measured on June–July 2026 ticks only.
- Newer August–November 2026 data is downloaded and kept apart. It joins only at a fresh start, after the spread scale is rechecked.

**Year split: not pinned**
- One owner note gives 2010–2017 for development and 2018–2025 for confirmation.
- The top-20 ideas on the demo were scored on 2010–2018.
- The owner fixes the split before the exam is frozen (input 5).

**Honesty checks**
- The rule is fixed: the later-year check, and the counting of every test toward the luck line.
- The old machinery for these was not proven on the newest search path.
- A learning test on a made-up landscape with planted answers exists. It beat matched random picking on the old code.

**The demo account**
- Currency GBP. Hedging account. The broker's clock runs at UTC+2.
- Its cap on working pending orders is 200.
- Its cap on open positions has not been checked.

### The machines

**Search server**
- 12 cores, Linux, about 900 GB of disk.
- RAM: to confirm. The old run had a 24 GB cap.
- GPU: none is known. Confirm.

**Robot server**
- A small Windows server, because MetaTrader 5 runs there.
- Target: 4 GB of RAM and 2 vCPUs.
- The 4 GB includes Windows and MetaTrader. MetaTrader measured about 0.3 GB.
- The owner pays for it only after demo trading is proven.

**Finite catalogue.** Today's 847-idea world would run out of untested settings after a few thousand rounds. Long lives depend on new parts joining. The scale proofs therefore use generated ideas.

### What the team will be given (inputs for the exam)

Honest status: the reference pack does not yet exist in this form. It is being prepared. The exam is frozen only when inputs 2–5 are delivered. If an item is still missing at build start, the team proposes it and the owner approves it.

1. **Price archives.** Dukascopy one-minute bars for the 7 pairs, for the years the old search used, to 2026-07-31. The August–November 2026 data comes separately.
2. **Reference pack (behaviour only, no code).** It contains:
   - for every part, its rules in words and golden cases (settings and prices in; trades, costs and scores out);
   - the cost rules;
   - zero-spread cases for both feeds;
   - a recorded rollover case: a wide 22:00 tick where the backtest stopped a trade the broker kept, and the broker charged swap on the close;
   - the heavy one-minute case: one backtest that made 2.46 million trades;
   - the qualification workload, meaning the mix of timeframes and parts in the 847-idea world.
3. **Scoring formulas.**
   - The old search's score rule, used for the learning benchmark.
   - The default rule: Sharpe, with the 50-trades-a-year floor and its partial credit.
4. **Learning benchmarks.**
   - The table below, with full round-by-round tables in the pack.
   - Both runs used real backtests on the practice years, the 847-idea world and the old score rule.
   - Each pair of runs shared a seed and had equal tests on each side.
   - Readings are at round 100, about 101,000 tests each.
   - The fixed made-up landscape with planted good ideas, for the section 6 stall test.

   | Seed | Old running chooser: best / ideas ≥ 1.5 | Better old chooser (never switched on): best / ideas ≥ 1.5 |
   |---|---|---|
   | First | 1.445 / 0 | 1.891 / 2 |
   | Second | 1.409 / 0 | 1.795 / 2 |

5. **Honesty settings**, fixed by the owner: the year split, the confirmation statistic, the pass mark for each scoring rule, and the luck adjustment.
6. **Demo account access.** The owner logs in to the terminal. Never ask for a password.

## 4. Fixed rules

1. **One system.**
   - Every part (entry, exit, filter, trade management, sizing, cost, scoring rule) has one source definition. That one copy runs in the backtester, the search and the robot.
   - Building that one source for each machine is allowed.
   - A second variant is not allowed. That means no hand-written or generated "fast" version, no live-only or test-only version, and no hand-kept list of what may trade live.
   - A GPU may run a part's logic only if the robot runs that same code. Otherwise it may be used only for work that is not a part's logic.
   - When a new part is built, it works in the robot automatically.
   - Every backtest can trade live. "We can only trade x percent of what we backtest" is a failure.
   - **Cost:** one cost model serves every backtest. The feed type is an input, so a zero spread is read correctly on each feed. The robot records the broker's real costs beside the modelled ones.
   - **Inputs:** one shared list of the inputs a part may read (prices, spread, volume, news calendar, currency rates for GBP). Each must exist live as it exists in the backtest. Before, a volume-based filter got no volume live, and the live news calendar showed as stale.
2. **Forex only.** Never suggest other markets.
3. **Costs.** ICMarkets baseline everywhere, as in section 3.
4. **Each pair is optimised on its own.** Never expect settings to carry across pairs.
5. **The scoring rule is a choice, like MetaTrader 5's optimisation criterion.**
   - The owner picks the rule as a setting. At least these are offered: net profit, Sharpe, balance (final balance), and custom rules the owner designs, such as a straight equity curve (high R²) or profit against drawdown.
   - With a fixed starting balance, net profit and balance may rank the same. Both are still offered.
   - A new rule is a part like any other: written once, added in one place, usable at once.
   - **What each backtest keeps.** Each backtest keeps a stated summary. State which historical observations remain available, their precision and size, and which rules they support.
     - Any rule computable from that summary switches with no backtest re-run.
     - A rule that needs more may re-run backtests. Every necessary re-run is counted and reported, separately from chooser repeats.
   - **Switching.**
     - Switching re-ranks all past results.
     - The next picks follow the new rule.
     - Nothing learned is thrown away, and the trial history is preserved.
     - Every switch counts toward the luck line, because choosing a rule after seeing results is an extra look.
   - Each rule has its own "good" line and its own pass mark, fixed before the run.
   - Trade-count floors are part of the chosen rule.
   - **Default until the owner changes it:** Sharpe, with a 50-trades-a-year floor per pair and partial credit below it, so the search steers toward busier settings.
   - **Older rule, for reference:** a September design ranked on full-window Sharpe, with a floor of −0.7 on the worst 2-year block and at least 75 trades a year per strategy (500 per team).
   - The owner's own words on what good looks like: "enough trades, and a straight-line profit, with low drawdown".
   - Whatever rule is chosen, the honesty rules apply in full.
6. **Honesty.**
   - Nothing counts until the later-year check passes. Under the old Sharpe-based grading, the pass mark was about 1.5.
   - Every test and every later-year look is counted toward the luck line.
   - Later-year outcomes never feed back into what the search picks next.
   - A graded study left uncounted makes the next grading refuse.
7. **Never lose learning for speed.**
   - Do not reset a life just to go faster.
   - The owner accepted fresh starts while building ("a few more fresh starts are fine while we build").
   - Before any reset, say plainly what learning it loses.
8. **Never make it worse.** Inside the new system:
   - A speed change must give exactly the same picks.
   - Its same-picks test must fail on a broken version and pass on the correct one.
   - Judge it on whole-round wall-clock seconds, at shallow and deep history.
   - A change that costs time stays off until it pays.
9. **"Exactly" on the robot.**
   - In a replay on the same prices, it means the same decisions and the same orders, with zero differences.
   - On real fills, the gap is measured against stated limits. Never claim "matches exactly" on real fills without those numbers.
10. **Robot sizing and timeframes.** These are the lead's reading; the owner did not object.
    - One-minute ideas trade live.
    - Trade size follows the tester: a share of the account, converted to GBP.
11. **Trade IDs never run out.** Design how they are handed out freely.
12. **A kill at any moment is safe,** for any process or all of them at once. The old system needed a "never interrupt a round" rule. Your design must not.
13. **Never delete what a running system needs.** When space is short, move data to cheaper storage rather than delete it.
14. **The robot's home is a small server.** Prove demo trading before the owner pays for one.
15. **Reviews do not gate demo trades.** They still gate anything with real money.
16. **Big things only.**
    - The owner: "No edge cases and wasted effort."
    - The lead's reading: safety that protects the one living run from a mistake that would stop it is core. Hand-slip and hostile-user cases are edge.
    - The lead's reading: skip fixes worth under about 5% of a round.
    - "Don't hunt for perfection" was said about starting the long run.
17. **Reports to the owner.**
    - Plain words, under 500 words.
    - "Solved or not" first.
    - Always the four core numbers.
    - "Made-up test scores" said up front for any practice run.
18. **Prove the four core numbers first (owner, 2026-11-28).** Build in two phases.
    - **Phase 1, core proof.** Build only what the search needs to run at real scale: the engine, the parts it runs, the chooser, what is kept, and restart. Parts are still written once (rule 1), so the robot can use them later. Phase 1 passes when one life shows speed, memory, learning and storage all under control together: the section 7 tests "First step", "Flat numbers", "Scale", "Learning" and "Kill at any moment".
    - **Phase 2, everything else.** The robot, broker failures, order caps, limits, data upkeep, moving data off the machine, the owner's views. Design them now, but build none of them until Phase 1 passes, unless one blocks a Phase 1 test.
    - **In Phase 1 a review may block on three things only:** the measurement is real; the picks are the same as before; none of the four numbers got worse. Every other finding goes on one line in the parked list.

## 5. What went wrong before

These are symptoms only. The old design is not described on purpose.

### Speed

- **Normal rounds** took about 245–260 s at round 1,650. One reading showed −0.5 s per 100 rounds since round 826, which is flat.
- **Restart rounds** took about 690–940 s.
  - Readings were 701, 749, 811, 824, 845 and 936 s. One older reading was 1,577 s.
  - They grew about 22 s per 100 rounds.
  - Spread over all rounds, restarts added about 33 s a round.
- **Throughput** was about 310,000 backtests a day (86,400 ÷ about 278 s).
- **Step growth.** Over bands about 300 rounds apart, five steps grew:
  - 24.1 → 26.9 s;
  - 7.9 → 10.6 s;
  - 7.6 → 9.4 s;
  - 5.8 → 6.3 s;
  - 4.8 → 5.4 s.
- **Restart work.** In one restart, a quarter of the work was re-loading saved state.
- **Wasted cycle time.** Earlier, 71% of a 3.5–3.8 hour cycle went on repeated full replays. Actual backtesting was about 0.6%.
- **Re-reading history.** One step fell from 77 s to 18 s when it stopped re-reading history.
- **Interrupted round.** A round recorded but not finished forced a full re-check. The next round took 8,877 s.
- **Timing noise** between runs is about 8% (235–280 s).

### Memory

- **Growth:** about 8–9 MB a round.
  - 2.26 GB at round 101.
  - 10.37 GB at round 976, with a peak of 14.2 GB.
  - The run had a 24 GB cap.
- **Near-miss.** Once only 357 MB was spare under the cap.
- **Restarts.** Real use was about 12 GB at a restart.
- **The holder was never named.** What held the memory at depth was never identified.
- **Heavy test.** One one-minute backtest made 2.46 million trades and held 11.2 GB.

### Disk

- **Growth:** 67–126 MB a round at various times, at worst about 20 GB a day.
  - After a fix, sources disagree: one says about 46 MB a round, another measured 55.6 MB over rounds 1,693–1,701.
- **Kept forever:** about 64 KB per backtest, almost all proof files. At round 1,701 the run held about 77 GB.
- **One file** reached 38.6 GB. Under 10% of it was still reachable.
- **Old copies.** 83 GiB of old copies piled up.
- **Room.** At one point there was room for only about 1.5 days of running.
- **Second disk.** Moving old rounds to a second disk would land 210–420 GB there a month. It moves the growth; it does not stop it.
- **Open choice.** What proof must be kept per test is still the owner's choice.

### Stops

- **Hidden limit.** A default 8 GiB limit in one store stopped the run. No new tests for 5.5 hours.
- **Cleanup.** A cleanup removed something the life depended on. The rescue was then killed by the memory cap.
- **Code move.**
  - An unrelated code edit made 6.2 GB of saved learning unreadable to the new version.
  - It was rebuilt in memory from about 4.97 million rows.
  - The memory cap killed the run 13 minutes after the move. Recovery took 28 minutes.
- **Mid-round kill.** If every process died mid-round, the life could not continue.
- **Same-picks test blind spot.** It started both sides fresh, so it could not see what a running life does on new code.

### Learning

- **Stalled best.** The best score sat at about 2.10 for about 460 rounds.
- **Chance-level share.** Tests in the best tenth sat at 10%, which is chance.
- **Copies.** Past 1,458 tests on one idea, half the good results were copies.
- **Neighbours ignored.**
  - Only 0.36% of a good idea's later tests were close neighbours of its best settings.
  - Those neighbours scored 1.3+ in 28.9% of tests, against 2.34% otherwise.
- **Better chooser never switched on.** On real backtests, a better chooser won two side-by-side runs at round 100 on different seeds:
  - best 1.891 against 1.445;
  - best 1.795 against 1.409.
- **Inside one idea,** the old chooser found scores above 0 in 34.2% of tests, against 1.7% for random picks. This measured "above 0", not "good".
- **Deep ideas matter.** 73 of 95 good results in one stretch came from ideas past 5,000 tests.
- **Made-up scores.** On a made-up test life, the best stopped rising after round 16, and steered picks dipped at a restart.

### Robot

- **Lateness.**
  - A bar acted on more than 15 s after its close could not take an entry.
  - Early readings (57%, 13%, 8.4%, and 12.8–18.9% with background jobs against 0.7% quiet) came from a tool later found to read the wrong clock. Treat them as rough.
  - Correctly measured, one robot missed 7–12% of bars for ordinary ideas, 21.8% for top-20 one-minute ideas and 26–33% for top-20 slower ideas.
  - Its successor missed 0 of 7,920, 0 of 7,920 and 8 of 7,800 in three windows: 0.03% overall.
- **Cost growth.**
  - Time per pass grew about 0.14 s an hour, with history and with the account's deal count.
  - Idle work over 114 ideas took 2.5 s every 7.5 s.
  - The link to MetaTrader 5 cost only about 5 ms a pass. Almost all the time was the robot redoing past work.
- **Match with the backtester.**
  - 1,320 of 1,352 judged trades were the same (97.6%). This excludes 50 trades not taken because the robot was late.
  - Counting those 50, the match was 1,320 of 1,402 (94.2%).
  - An earlier robot reached 492 of 495 judged (99.4%), with 78 late trades excluded.
  - None of the 32 misses was a wrong entry decision. 23 came from how the backtester modelled the live price.
- **Size.**
  - About 18 MB per idea, growing about 1.9 MB per idea per trading day.
  - 3.5 GB of logs a trading day for 114 ideas.
  - A restart path dropped one setting, costing about 1.5 GB.
  - The old robot ran 114 ideas at about 2.6 GB on a large laptop. On a 4 GB, 2-vCPU server it was estimated, not measured, to carry about 55 ideas on day one and 25–35 after a month.
- **Stuck ideas.** Two ideas stuck "awaiting the broker's report" after a 20-second terminal drop. A restart did not clear them.
- **Trade IDs.** Trade IDs ran out after seven fresh deploys.
- **Reboots.** Nothing started the robot again after a reboot.

### Lessons, as principles

- **Flat slopes.**
  - Work, memory and disk per round must not grow with history or with the number of ideas.
  - The finish line is a flat slope, never "it fits at 4,000 rounds".
  - To claim growth, take two readings under the same conditions.
- **Bounded keeping.** Anything kept forever needs a hard size limit, or must move off the main machine.
- **Measure first.**
  - Measure the running system before fixing it. A guess put 95% of robot time in one place; a real sample showed 48% somewhere else.
  - Find growth by measuring everything at two depths. Fix the biggest one or two first.
- **Restarts.** A restart must cost about the same as a normal round. A kill must never cause hours of re-checking.
- **Memory readings.** Report real memory use, not file cache. Leave room for the worst moment.
- **Fallbacks.** A space-saving trick must never turn a safe fallback into a crash.
- **Learning.** Judge it on several seeds, by a rule fixed before the start, and show it as a picture.
- **Long-life testing.** Test by continuing one long life across code versions.
- **Robot work order.** On the robot, rank work by "lighter and steadier", not by milliseconds.

## 6. Targets

This is the one full table. The team may argue a stretch down with evidence from the first build step. A must changes only with the owner's yes. Design to every must.

### Search

All times are whole-round wall-clock times on the qualification workload (input 2). That workload includes one-minute ideas and the heavy case.

| Target | Must | Stretch | Why (from section 5) |
|---|---|---|---|
| Seconds a round, every round; a restart round timed from program start | Under 120 s | Under 30 s | Normal rounds took 245–260 s, restart rounds 690–940 s. |
| Overhead a round (time not spent backtesting) | ≤ 30 s | ≤ 5 s | Backtesting was about 0.6% of an old cycle. A share target would reward a slow backtester. |
| Backtests per 24 real hours, planned restarts included, on the 12-core server | 700,000 | 2.8 million | About 310,000 a day before. 86,400 ÷ 30 s = 2.88 million. |
| Flat with depth: medians of repeated matched batches, normal and restart rounds apart | Round 20,000 within 8% of round 1,000 | Within 5%, and flat from 847 to 10,000 ideas | 8% is the timing noise. Old normal rounds were flat, but restarts grew 22 s per 100 rounds. |
| Memory peak, real use, all processes, a restart and the heavy case running beside normal work | Under 6 GB | Under 3 GB | 10.37 GB at round 976, a 14.2 GB peak, 12 GB at restart, a 24 GB cap. The heavy case held 11.2 GB; show how it fits. |
| Memory growth, measured over at least 5,000 rounds | ≤ 50 MB per 1,000 rounds | No measurable slope (under 10 MB per 1,000 rounds) | It grew 8–9 MB a round, and the holder was never named. |
| Disk a round on the main machine, after the first 100 rounds | Under 5 MB | Under 1 MB | It kept 46–64 MB a round (about 64 KB per backtest) forever. |
| Disk total on the main machine, temporary peaks included | ≤ 200 GB. Anything moved off is packed, comes back within a stated time, and its monthly bytes are reported | ≤ 60 GB at 50 million results, nothing moved | About 77 GB at round 1,701; at times 1.5 days from full; a second disk would take 210–420 GB a month. |
| Learning benchmark: 5 fresh seeds, 847-idea world, practice years, old score rule, about 101,000 tests each | On 4 of 5 seeds: best ≥ 1.80 and at least 2 ideas ≥ 1.5; beats matched random picking on unique good results per test on every seed | The same within 50,000 tests | The better old chooser reached 1.891 and 1.795, with 2 ideas ≥ 1.5 each (section 3, input 4). |
| Learning shows: share of good results | Higher in the second half of each run than the first, on every seed | Same, with the gap reported per seed | The best tenth sat at chance (10%). |
| Learning keeps finding (made-up landscape, practice years only) | New good ideas arrive in every 500-round block until 90% of the planted good ideas are found | Until 95% are found | The best score sat flat for about 460 rounds. The search never reads later-year scores. |
| Repeats | 0 exact repeats; near-copies (defined by the design before the run) under 5% of good results | Near-copies under 1% | Past 1,458 tests on one idea, half the good results were copies. |
| Scoring switch | For a rule computable from the kept summary: 50 million results re-ranked in under 10 minutes; zero backtests re-run; next picks follow the new rule; rankings and next picks verified against independent scoring. For any other rule: every necessary re-run is counted and reported, separately from chooser repeats. The trial history is preserved | Within one round's time and memory budget | Owner decision: switching must not lose learning. |

### Robot

| Target | Must | Stretch | Why (from section 5) |
|---|---|---|---|
| Replay on the same prices | 100% the same decisions and orders | 100% | The owner's meaning of "exactly". |
| Real demo fills | ≥ 98% (see the match rules below), with zero robot-decision misses, and ≥ 99% among trades the robot was on time for | ≥ 99.5% | Old 114-idea match was 97.6% on-time and 94.2% with late trades counted; earlier 99.4% excluded 78 late trades on 94 ideas. Most misses came from live price/bar-physics gaps, none from entry decisions. |
| Late bars, across all closes (reported per timeframe), in the 30-day soak and 1-vCPU load test | Under 0.1% overall; at most 1 late bar per idea on timeframes with under 1,000 closes | Under 0.01% overall; 0 late bars on timeframes with under 1,000 closes | Old successor hit 0.03% overall (8 of 23,640) in quiet windows; predecessor missed 7–33%. Background jobs made it late. |
| Time and memory per idea | Flat over 30 days | Flat over 90 days | Pass time grew about 0.14 s an hour; memory about 1.9 MB per idea a day. |
| Ideas on a 4 GB, 2-vCPU Windows server (Windows and MetaTrader included), 30 days, no human help | 114 | 300 | The old robot ran 114 on a large laptop and was estimated at 25–35 after a month on this server. Above 200, the 200 pending-order cap and the unchecked position cap may need a second account. |
| New part, in steps | Searched in the running life within 1 hour, no restart. An idea picked for demo is demo-ready within 1 hour, no human step. Built to searched to demo-ready in under 1 week | 10 minutes; 10 minutes; under 24 hours | Owner's chain. The first demo order is timed apart, because markets close. A part that fails its checks never deploys. |
| Logs a day, at the must idea count | Under 200 MB | Under 50 MB | 3.5 GB a day for 114 ideas. |
| Recovers unaided from a reboot, a frozen terminal, a broker drop and a 20 s terminal drop, with nothing left stuck | Trading again within 15 minutes of the cause clearing | Within 2 minutes | Two ideas stuck after a 20 s drop. Nothing restarted the robot after a reboot. |

**Match rules for real demo fills.**
- **Denominator:** all trades the backtest expects on the robot's own recorded broker bars, plus any extra trades the robot made. Late trades count as misses.
- **Sample:** at least 1,000 trades, reported per timeframe.
- **Tolerances:** the matching fields, timing and pip tolerances are declared before the run. The team proposes them; the owner signs them off.
- **Misses:** zero misses may come from robot decisions. Every miss is explained by its cause.

**Late bars.** A bar counts as late if the robot acts on it more than 15 s after it closes, or never reads it. The design may use a stricter line. Broker/feed outages and injected reboot or terminal-freeze recovery windows are counted and reported separately.

### Scale

| Target | Must | Stretch |
|---|---|---|
| Rounds in one life | 20,000+ | 60,000+ |
| Stored test results | 50 million (pre-loading allowed) | 150 million |
| Ideas | 10,000+ | 30,000+ |
| Parts | 300+ | 900+ |
| Pairs | 28 | Every pair the broker offers |

- Depth and scale history are grown on generated ideas with made-up scores.
- Timing at depth uses matched real qualification batches (normal and restart rounds, the heavy case included) at rounds 1,000 and 20,000. Real throughput is measured over 24 hours at full must-scale history.
- At least 2,000 rounds are also run on real backtests.

### Older owner lines

The new targets tighten these earlier owner speed lines:
- a round ready in under 300 s, every round;
- a restart under 900 s;
- deep rounds under 1.5 times shallow ones;
- a round ready in under 5 minutes, every round, to 5,000 rounds.

## 7. The exam

Any design must show how it passes each test. Where a test needs a measurement, predict the number first. "Input n" refers to the list in section 3.

### First step

| Test | What passing means | How to show it |
|---|---|---|
| Cost of one backtest | The real cost of light, heavy and one-minute backtests is measured, with a flat round time, before anything else is built. | Time the qualification workload (input 2). Compare with the design's predictions. |

### One system

| Test | What passing means | How to show it |
|---|---|---|
| One definition per part | Each part's logic has one source definition, built for each machine, with no part-specific code anywhere else. | Trace each part to its one definition. Show that the search and robot code name no individual part. |
| Mutation | Editing a part once changes the backtest, the search and the live replay in the same way. | Change one part in one place. All three outputs shift identically. |
| New part joins mid-life | A new part, added in one place, gets tests in a running life with no restart. It then reaches replay and demo with no other change. | Add a part at round N. A change list shows nothing else was touched. Its ideas get tests. Before the run, fix the selection setting and a qualifying case that earns selection under it. Time addition, first search and automatic demo readiness. Verify the first eligible demo order during market hours and report its time separately. |
| Every part trades live | 100% of the catalogue trades live. Each part is exercised on a case where it changes the outcome. Trailing exits trail live. | Report two counts after every change: parts that trade live, and parts whose live replay equals the backtester. |
| Same inputs live | Every input a part reads exists live as in the backtest, including volume, news calendar and currency rates. | Compare inputs per part in a replay. A part with a missing live input fails the check. |
| Failing part | A part that fails its own checks is never searched or deployed. | Add a broken part. Show the refusal. |

### Scoring choice

| Test | What passing means | How to show it |
|---|---|---|
| Choose the rule | The same search runs on net profit, Sharpe, balance or a custom rule, chosen as a setting. | Run the same tests under each rule and show each ranking. |
| Add a custom rule once | A new rule, such as equity-curve R², is added in one place and works at once. | Add it. A change list shows nothing else was touched. |
| Switch at depth | For a rule computable from the kept summary, re-ranking needs no backtest re-run and meets its time limit. The next picks follow the new rule. Nothing learned is lost, and the trial history is preserved. For a rule needing observations that were not kept, every necessary re-run is counted and reported, separately from chooser repeats. | Switch between rules computable from the kept summary at a life holding 50 million results. Count backtests run during the switch: zero. Check rankings and next picks against an independent scoring of the same history. Switch to a rule needing observations that were not kept, and show its re-runs counted and reported apart from chooser repeats. |
| Switch is counted | Every switch adds to the luck line. | Show the luck count before and after. |
| Honesty holds | The later-year check and the luck line apply under every rule, each with its own pass mark. | Show both on two different rules. |

### Matching and honesty

| Test | What passing means | How to show it |
|---|---|---|
| Trusted results reproduced | Same trades, costs and scores as every golden case in the reference pack. | Run input 2 on input 1. |
| Two machines | Identical trades, scores and picks on the search server and the robot server. | Run the same life and the same replay on both. |
| Speed change | Same picks. | The same-picks test fails on a broken version and passes on the correct one. |
| Damage caught | Damaged or changed stored data is reported and refused, never used quietly. What is checked is exactly what is then used. | Corrupt data at rest. Change data between the check and the use. Show the refusal each time. |
| Uncounted study | Grading refuses. | Leave one study uncounted. |
| No peeking | Later-year outcomes never reach the chooser. | Plant a later-year result. Show that the picks do not change. |
| Real test runs | Tests run on the target machine's exact runtime version. None skip. Tests are not tied to one engine build. | Test log on the target. Rebuild the engine and rerun. |
| Fair comparisons | Side-by-side runs are judged by a rule written before the start. | The rule, its date and the result. |

### Long life

| Test | What passing means | How to show it |
|---|---|---|
| Harmless code edit | Saved learning is kept, not rebuilt. | Continue one life across two code versions. |
| Kill at any moment | Kill any process, or all of them at once, at random moments, mid-round included, and during long jobs. The restart round is under 120 s. Nothing is lost. The picks are the same. | Random kills and cut connections during a long run. |
| Limits | Every size limit is listed with its value. None is below the scale targets. Reaching one is reported and never stops the run unsafely. | Test near each limit with lowered thresholds, and inject exhaustion. |
| Same settings | A restart carries exactly the settings of the first start. | Compare settings before and after. |
| Safe cleanup | Cleanup can never remove what a running life needs. | Run cleanup during a live run. |
| Heavy case | The 2.46-million-trade case runs beside normal work inside the memory target. | Run it with a full round in progress. Show the peak. |
| Throughput | 700,000 completed, counted backtests in 24 real hours, planned restarts included. | 24-hour run on the 12-core server. |
| Move and restore | If data moves off the main machine, it comes back within the stated time and is used correctly. | Move old data off, bring it back, check it, and time it. |
| Scale | The search meets its time, throughput, memory and disk targets at 50 million results, 10,000 ideas, 300 parts and 28 pairs. | Use generated scores to test history growth and accounting through round 20,000. At the two specified depths, run matched real qualification batches, including restarts and the heavy case. At full must-scale history, measure completed real backtests over 24 hours. Report time, memory, disk and learning together, identifying each workload. Grade learning separately on the five real 847-idea benchmark runs. |
| Flat numbers | Time, memory and disk meet target on the same life. Round 20,000 is within 8% of round 1,000. The five real 847-idea runs meet the learning benchmark. | Report all four together (time, memory, disk and learning), identifying each workload. Measure at two depths early. Grow to 20,000 rounds on made-up scores to test history growth and accounting. Then time matched real-backtest qualification batches (normal and restart, the heavy case included) at rounds 1,000 and 20,000. Also run 2,000 real rounds. At full must-scale history, measure completed real backtests over 24 hours. Grade learning separately on the five real 847-idea benchmark runs. |
| Learning | Benchmark targets met on 5 seeds against input 4 (second-half share and repeat caps included); no restart dip; made-up landscape finds new good ideas every 500-round block until 90% are found. | Tables and a picture that visibly rises to the right. |

### Robot

| Test | What passing means | How to show it |
|---|---|---|
| Recorded-day replay | 100% equal at every input, including a busy close and a restart with work outstanding. | Record a day on demo, then replay it through the real robot loop. |
| Zero spread | A broker-bar 0 is charged as 0. An archive 0 means missing. | The zero-spread cases in input 2. |
| Rollover | A backtest stop on a wide rollover tick that the broker kept open shows as a labelled difference. The broker's swap appears in the record. | The recorded rollover case in input 2, and live rollovers during the soak. |
| Late bars and downtime | No entry is sent late after downtime. Lateness uses the wall clock at the moment of the read. | Pause the robot, then resume. |
| Broker refusal | A refusal frees the idea. An entry is never sent twice. A missing reply is not treated as a refusal. | Simulated refusal, silence and a late fill. |
| Stop protection | A retried stop never replaces a tighter one. An open trade with no stop gets one. | Fixed cases. |
| No lost or double orders | A crash at any moment never loses track of an order that may have reached the broker, and never sends one twice. | Kill the robot at every step of sending an order. |
| Trade IDs | They never run out, even across many fresh deploys. | 1,000 simulated deploys. |
| Terminal drop | Nothing stays stuck after a terminal drop. | Cut the link for 20 s. |
| Sizing | Trade size equals the tester's share of the account, converted to GBP. | Compare sizes on a recorded day. |
| Order caps | The robot stays inside the broker's pending-order and position caps and reports when it would exceed them. | Many ideas signalling at once. |
| Lateness under load | Under 0.1% overall, and at most 1 late bar per idea on timeframes with under 1,000 closes, with one vCPU kept busy by another job. | Load test in the capped virtual machine. |
| Real fill match | Meets the match rules in section 6 over at least 1,000 trades. | Daily tables during the soak, per timeframe. |
| 30-day soak | 114 ideas on 4 GB and 2 vCPUs, Windows and MetaTrader included. Logs under 200 MB a day. Time and memory flat. Recovers from a reboot, a frozen terminal and a broker drop. | First in a capped virtual machine on the demo account. Pass a 5-day slope gate before the full 30 days. Only then the paid server. |

## 8. What we want back

A detailed specification and design, not code. It must include the following.

1. **Language or languages, and why.**
   - Any language is allowed.
   - A GPU is allowed within rule 1.
   - Judge by speed, safety and fit for each part.
2. **One copy serving all three uses.**
   - Show exactly how one definition of each part serves the backtester, the search and the robot.
   - Show why this costs neither the robot's speed nor the search's speed.
3. **The shared input list.** Every input a part may read, and how each is supplied identically live and in backtests.
4. **Flat work.** How work per round stays flat as history and ideas grow, and why nothing re-reads or redoes the past.
5. **Memory and disk budgets, with arithmetic,** at round 1,000 and round 20,000, and at 50 million results.
   - What is kept per test, for how long, and where.
   - The cost of each proof-keeping option, for the owner's choice.
   - If anything moves off the main machine: how it is packed, moved and brought back.
6. **Scoring rules.**
   - How rules are chosen and added once.
   - How rules computable from the kept summary switch mid-life with zero re-runs. How any re-run another rule needs is counted and reported separately from chooser repeats, with the trial history preserved.
   - Which historical observations each backtest keeps, their precision and size, and which rules they support.
   - How switches are counted toward the luck line.
7. **Learning.**
   - How the chooser picks.
   - How it uses what is known about good results. The old search almost never tested near its best results.
   - How it avoids repeats and near-copies.
   - How new parts join with no restart.
   - How later-year looks are counted and kept away from the chooser.
   - How learning is shown as a picture.
8. **The robot.**
   - How it stays light and fast, and how it matches the backtester.
   - How it handles broker refusals and silence.
   - Show how trading resumes after reboot, terminal freeze or broker loss, how disk pressure and clock error are detected, and how the owner learns of persistent failure.
9. **Data upkeep.** How prices are topped up every day, and how the spread scale is rechecked.
10. **Restarts and kills,** for both the search and the robot.
11. **Predicted numbers for every target,** with the arithmetic.
12. **The biggest risks,** and what you would do about each.
13. **A build plan in small steps,** in the two phases of rule 18. The first step is the measurement in section 7. Each step proves one number before the next step starts. Phase 2 steps start only after Phase 1 passes.
    - Open the design with **one chapter on how speed, memory, learning and storage stay under control**, with the arithmetic, before any other part.
14. **How each exam test will be run,** and which inputs from section 3 it uses.
15. **Running unattended.** The search and the robot run day and night with nobody watching.
   - How a stalled or dead run, low disk, low memory or a leftover job is spotted, and how fast.
   - Which safe fixes happen by themselves, and which are never automatic (deleting anything in use, changing trading settings).
   - How the owner gets one short plain-English morning summary (the four numbers, robot match rate, yes/no decisions) and an alert only when a decision is needed. Messages go by Telegram, never email.

## 9. Freedom

- Start fresh. Copy or assume nothing from the old system: not its structure, storage, chooser, language or robot.
- The only fixed points are sections 3 and 4.
- A fresh start of the search is allowed.
- The targets in section 6 are decided. Design to every must.
  - A stretch may be argued down only with evidence from the first build step.
  - A must changes only with the owner's yes.
