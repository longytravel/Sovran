# Forex Strategy Search and Demo Robot: Design and Specification

*This is a design only, with no code. Build step 1.1 checks every number marked **predicted** before anything else is built (rule 18). Where the brief leaves a fact open (server RAM, disk type, year split, scoring formulas), the design states its assumption and says what changes if the assumption is wrong.*

**Fresh start (rule 7).** This design starts a new life from zero. It loses the old life's roughly 1,700 rounds of tested settings, its best-known ideas and its chooser history. None of these are imported, because their scores came from code we do not copy. Inside the new system, any later reset is announced beforehand with the same plain statement of what it loses.

---

## Chapter 0. How speed, memory, learning and storage stay under control together (Phase 1)

### 0.1 The one idea

Every piece of work in a round has a fixed size, chosen at the start of a life. A normal round appends result rows. It reads the exact tested-setting index to confirm possible repeats and, at checkpoints, to fold new keys into the partitions they touch (§5.2).

- **Speed stays flat.** A round is 1,000 backtests plus a fixed amount of bookkeeping. The bookkeeping does not grow with history.
- **Memory stays flat.** Every in-memory structure is allocated at its full stated capacity when the life starts. Nothing grows with depth.
- **Storage stays small and bounded.**
  - Each backtest leaves one compact summary row, about 0.82 KB.
  - Proof comes from reproducibility, not from stored trade lists. The same settings on the same data with the same build always give the same trades.
- **Learning does not cost memory.**
  - The chooser keeps a bounded state per idea, about 9 KB. It never keeps a growing list of past tests.
  - The only exception is a fixed-size "already tested" filter. It is sized at the start and never enlarged.

### 0.2 Working assumptions (replaced by measurements in step 1.1)

| # | Assumption | If wrong |
|---|---|---|
| A1 | Practice window is 8 years (2010–2017), which is 96 months | 9 years adds 12% to backtest time and row size |
| A2 | About 372,000 one-minute (M1) bars per pair per year, so 2.98 M bars in 8 years | Scales linearly |
| A3 | Qualification mix is 20% each of M1, M5, M15, H1 and H4 ideas | Input 2 gives the real mix |
| A4 | Cost per (backtest, bar) is 80 ns. Checking stops inside a higher-timeframe bar costs 10 ns per M1 bar, with 40% time in market. Each trade costs 200 ns | Step 1.1 measures all three |
| A5 | 12 worker processes on 12 cores; the coordinator's own work is about 1% of one core | Hyperthreads are measured, not assumed |
| A6 | Disk reads at least 1.5 GB/s (NVMe class) | The SATA case is shown where it matters |
| A7 | Search server RAM is at least 8 GB | The design fits in about 3.1 GB anyway |

### 0.3 Speed: arithmetic

Cost of one backtest = bars × 80 ns + in-market M1 sub-bars × 10 ns + trades × 200 ns.

| Kind | Bars (8 y) | Bar work | Stop checks inside bars | Trades | **Predicted** |
|---|---|---|---|---|---|
| M1 | 2.98 M | 238 ms | (already M1) | ~15k: 3 ms | **~240 ms** |
| M5 | 596 k | 48 ms | 1.19 M × 10 ns = 12 ms | small | **~60 ms** |
| M15 | 199 k | 16 ms | 12 ms | small | **~28 ms** |
| H1 | 50 k | 4 ms | 12 ms | small | **~16 ms** |
| H4 | 12.4 k | 1 ms | 12 ms | small | **~13 ms** |
| Heavy case (M1, 2.46 M trades) | 2.98 M | 238 ms | — | 2.46 M × 200 ns = 492 ms | **~0.73 s** (band 0.5–3 s) |

- **Mean over the mix:** (240 + 60 + 28 + 16 + 13) ÷ 5 = **71 ms** of core time.
- **One round of compute:** 1,000 × 71 ms = 71 core-seconds. Over 12 cores that is **5.9 s**.
- **Overhead a round:** about **1.5 s** (picks, writes, checkpoint, tail idle; Chapter 4).
- **Central prediction:** about 7.5 s a round.
- **Planning figure:** **15 s a round.** This doubles the per-bar cost to cover heavier real parts and the hyperthread uncertainty.
- **Margins:** the must (120 s) is 8× the planning figure. The stretch (30 s) is 2× it.
- **Restart round:** **19 s** (15 s plus about 4 s of start-up; Chapter 10).

The old 245–940 s rounds came from replaying and re-reading history. No step in this design does either (Chapter 4).

### 0.4 Memory: arithmetic

All structures are allocated at full capacity at life start. Figures are for full scale (10,000 ideas, 28 pairs).

| Holder | Size | Grows with depth? |
|---|---|---|
| Coordinator runtime | 40 MB | No |
| Chooser state, active rule: 10,000 ideas × 9 KB (includes 32 × 64 B elite sketches) | 90 MB | No (fixed per idea) |
| Warm rule states: 3 more rules × 10,000 × 6 KB (includes 32 × 64 B elite sketches) | 180 MB | No |
| Already-tested filter, capacity 160 M tests, about 14.5 bits each | 290 MB | No (preallocated, never enlarged) |
| Free-count index page cache (**predicted**) | 64 MB | No (fixed, allocated at life start) |
| Ledger, top lists, write buffers (open index runs included) | 40 MB | No |
| 12 workers × 16 MB (runtime and batch scratch) | 192 MB | No |
| Heavy case extra (no trade list is held) | 16 MB | No |
| Monitor | 30 MB | No |
| **Normal private memory** | **≈ 0.94 GB** | |
| Peak extras: cold-rule switch scan 160 MB, later-year grader 300 MB (Phase 2), restart read buffer 64 MB | +0.52 GB | Transient |
| **Peak private memory** | **≈ 1.46 GB** | |
| Price data in sealed shared memory: 28 pairs × 2.98 M bars × 20 B (M1 plus derived timeframes) | 1.67 GB (0.42 GB for the 7 qualification pairs) | No |
| **Peak, everything counted** | **≈ 3.13 GB at full scale (1.46 + 1.67); ≈ 1.6 GB on the qualification workload (1.21 + 0.42)** | |

The heavy case held 11.2 GB before because it kept 2.46 million trades in memory. Here every backtest folds its trades into a fixed-size running summary as they happen. The heavy case is therefore just one more 16 MB worker.

**If step 1.5a freezes a `parzen` configuration (7.6).**
- Each idea keeps a shared 224-test ring: settings 32 B plus the scores of the 4 warm rules (the active rule plus 3) at 4 B each, so about 11 KB.
- Each of those 4 rules also keeps, for that idea, its own 32 elite settings and scores (about 1.2 KB per rule) and its own exact windowed study state.
- That is about 15 KB per idea: about 0.15 GB at 10,000 ideas, or 13 MB at 847 ideas.
- To that add `parzen`'s bounded estimator state for each of the 4 rules. No source gives that state's size, so it is measured in step 1.5a and charged to the memory budget.
- The full-scale peak becomes about 3.28 GB plus that state. The must is still met. The table above is for the provisional chooser.

**Free-count index cache.**
- The unused-setting rule (7.1) keeps the resident pages of its free-count index in a fixed cache.
- The free-count index keeps a fixed 64 MB page cache, allocated at life start (**predicted**). Normal private memory is 0.94 GB; the full-scale peak is 3.13 GB.
- It does not grow with depth.

### 0.5 Storage: arithmetic

Per backtest, on the main machine:

| Item | Bytes |
|---|---|
| Summary row (Chapter 6), compressed, including the 64-byte trade sketch and the 8-byte ending balance | ~822 |
| Pick record in the exact tested-setting index (a duplicate of the row's key, so lost rows can be rebuilt) | 30 |
| Rule score columns (6 offered rules × 4 B) | 24 |
| Trade lists for good results only (~2% of tests × ~5 KB), until the 3 GB proof ring is full | ~100 |
| Free-count index (**predicted**, band 8–80) | ~24 |
| Metrics and logs | 20 |
| **Total** | **~1.02 KB, so 1.02 MB a round. Must met. Stretch missed under option B, met under option A (0.92 MB)** |

Totals:
- **50 M results:** 50 M × 0.822 KB rows = 41.1 GB. With the index, the free-count index, scores, proof ring and logs, about 49 GB. Fixed items bring it to **about 58 GB**: prices 5 GB, snapshots 1.2 GB, builds 2 GB, staging 1 GB.
- **150 M results:** about **150 GB**.

Nothing needs to move off the machine at either size.

### 0.6 Learning: how it stays under control

- **Two-level chooser.**
  - An idea layer shares tests among ideas, using a few fading counts kept per idea. The provisional rule is discounted Thompson sampling.
  - Inside an idea, the provisional searcher is the fixed card. It has three methods: neighbour moves around the idea's best results, a good-against-all density model, and plain random picks.
- **The final chooser is picked by a pre-registered test, not by a guess.**
  - The evidence cannot settle three questions:
    - discounted Thompson sampling against TS-UCB and greedy;
    - the card against the off-the-shelf `parzen` preset;
    - whether the 10% exploration floor is needed.
  - A head-to-head on made-up landscapes settles them in step 1.5a, before the chooser is frozen. It tests every combination (7.6).
  - Apply §7.6 pass lines 6–7 for cost and memory.
- **Bounded state.** All of it is fixed-size per idea.
- **No exact repeats.** The preallocated filter makes them impossible. Each positive is confirmed in the exact on-disk index.
- **Near-copies avoided.** Copies are judged on behaviour (trade overlap), not on settings.
- **Deterministic picks.** Picks are a pure function of the seed and the committed results. A kill therefore cannot cause a "restart dip", and a speed change can be checked pick for pick.
- **Fixed exploration floor.** 10% of tests are uniform random, unless the head-to-head freezes a 0%-floor configuration. This keeps the search finding new ideas and gives a built-in random baseline.

### 0.7 How the four pull against each other, and the settings that balance them

| Lever | Helps | Costs | Setting |
|---|---|---|---|
| Summary resolution (monthly sums, Chapter 6) | Scoring switches without re-runs | ~0.82 KB a test of disk (64-byte trade sketch included) | Monthly, fixed before Phase 1 freezes |
| Filter capacity | Zero repeats at any depth | 290 MB fixed memory, never enlarged | 160 M tests (above the 150 M stretch). Past it, every positive is confirmed in the exact index |
| Elites kept per idea (K) | Neighbour search near the best results | 1.6 KB per idea, plus 2 KB of elite trade sketches | K = 32 |
| Pick lag (picks for one epoch use results up to two epochs back) | No idle workers, deterministic picks | Learning sees results at most 500 tests late: two intervening epochs contain at most 500 issued picks (0.5% of a 101k benchmark) | Lag = 2 epochs of up to 250 |
| Warm rules | Instant switch between registered rules | 60 MB per rule at 10k ideas | 3 warm rules plus the active one |
| Checkpoint interval | Fast restart | Up to ≈ 307 MB of dirty pages every 10 rounds at full scale (≈ 0.03 s a round) | Every 10 rounds |
| Proof option | Trade lists on hand | Disk | Good results only, in a 3 GB ring |

### 0.8 What Phase 1 builds, and only that

**Built in Phase 1:**
- the engine;
- the parts used by the 847-idea qualification world, written once (rule 1);
- the cost part, with feed type as an input;
- the old score rule and the default Sharpe rule;
- generated parts and ideas for the scale proof;
- for the pre-registered head-to-head (7.6): the chooser configurations, the matched random baseline and the generated landscape;
- then the one frozen chooser, the already-tested filter and the exact tested-setting index;
- the result store, checkpoints and luck counters;
- restart and kill safety.

**Not built in Phase 1:**
- the robot and the MetaTrader bridge, including the robot-replay part check (2.4, check 6);
- broker failure handling;
- the later-year grader;
- the scoring-switch job;
- data top-up;
- moving data off the machine;
- limit-exhaustion handling, watermarks and overflow queues (built and tested in Phase 2). Only a specific limit check that blocks a named Phase 1 test is brought forward;
- the owner's views beyond a metrics file.

### 0.9 When Phase 1 passes, and what may block it

- **Pass:** one life shows all four numbers under control together. The proof is the section 7 tests "First step", "Flat numbers", "Scale", "Learning" and "Kill at any moment" (steps in Chapter 13).
- **Review blocks only on three things:** the measurement is real; the picks are the same as before; none of the four numbers got worse.
- **Every other finding** goes on one line in the parked list (Appendix B).

---

## Chapter 1. Languages, and why

| Component | Language | Why |
|---|---|---|
| Parts (all kinds), engine, chooser, store, robot | **Rust**, one pinned toolchain | Native speed with no garbage-collector pauses, and memory safety. The same source compiles for Linux (search) and Windows (robot). Parts live in a crate with **no operating-system access** (no files, clock, threads or network), so a part cannot read anything outside the shared input list. |
| Maths in parts | Rust, using one pure-Rust maths library compiled into the parts | `exp`, `log` and similar give bit-identical results on Linux and Windows. No fast-math, no automatic fused multiply-add, and one CPU feature baseline for both targets. |
| Chooser library (challenger only; kept only if it wins step 1.5a) | Rust: the `parzen` crate, release pinned at step 1.5a | Off-the-shelf TPE with bounded estimator state. Its MSRV is Rust 1.89, so the pinned toolchain is 1.89 or newer. It is linked only into the search coordinator, never into parts or the robot. |
| MetaTrader link | **MQL5**: a small "bridge" Expert Advisor of about 400 lines | MetaTrader 5 only runs MQL5 inside the terminal. The bridge contains **no part logic**. It only moves a fixed set of messages over a named pipe to the Rust robot: bars, ticks, account, positions, orders, deals, order requests and calendar. |
| Owner views and reports | Rust, writing static HTML/SVG and plain text | No extra runtime on either server. |
| Build and test scripts | Shell / PowerShell | Glue only. |

- **No GPU.** None is known on the server. Rule 1 would allow one only for work that is not a part's logic, and the arithmetic in Chapter 0 shows it is not needed.
- **No Python in the running system.** It would add memory and a second runtime to keep identical. It may be used in owner-side exam tools that never make decisions.

---

## Chapter 2. One copy serving all three uses

### 2.1 What a part is

A part is **one source file** in the parts crate. That file declares:

1. Its name, kind (entry, exit, filter, trade management, sizing, cost or scoring rule) and version.
2. Its settings, each with a search grid (numbers, steps, choices).
3. The inputs it reads, by name, from the shared list (Chapter 3).
4. The state it keeps between bars, with a declared upper size. Windows use shared ring-buffer helpers, so every part does O(1) work per bar. Rolling maximum and minimum use a monotone queue, never a rescan.
5. Its step rule. Given its state, the current input frame and a read-only view of its own position, it updates its state and returns a signal or an order intent.
6. Its golden cases from the reference pack: settings and prices in; trades, costs and scores out.
7. Its own checks (2.4).

A compile-time registry collects every part file automatically. Adding a file is the whole act of adding a part. No list anywhere names parts.

### 2.2 One engine loop, three hosts

The **runtime** is one library. It composes an idea's parts into a fixed pipeline: filters → entry → sizing → cost → trade management → exit. It advances the pipeline one bar at a time and emits order intents (open, modify stop or target, close) to a **broker interface**.

| Use | Host program | Broker interface | Input frames from |
|---|---|---|---|
| Backtester | `worker`, run on one test | Simulated broker (engine code, not a part). It fills by the reference pack's fill rules, using the cost part | Archive or recorded broker bars |
| Search | The same `worker`, fed batches by the coordinator | Simulated broker | Archive (practice years only) |
| Robot | `robot.exe` | MetaTrader 5 through the bridge | Live bars from the bridge |

All three link the **same compiled parts library and the same runtime**. "Building that one source for each machine" means the Linux build and the Windows build. There is no hand-written or generated fast version, no live-only or test-only version, and no allow-list.

### 2.3 Why this costs neither side any speed

- **Search.** The streaming step rule already is the fast form: O(1) work per bar, native code, no interpretation. The extra speed comes from engine code that is not part logic:
  - the worker runs a batch of tests on the same pair and timeframe in lockstep, so price bars are read once from cache;
  - identical part instances inside a batch are computed once, for example the same entry settings under 40 different exits;
  - the longest tests are scheduled first, so the round does not wait on stragglers.
- **Robot.**
  - Each new bar costs each idea one step call, about 10–50 µs. 300 ideas on M1 cost about 15 ms of CPU a minute.
  - The robot never replays history. Its state is saved and restored (Chapter 10).
  - Dynamic dispatch costs a few nanoseconds per call, which is negligible on both sides.

### 2.4 Checks that gate every part (a failing part is never searched or deployed)

The build pipeline runs these checks on each part:

1. Its golden cases.
2. A **determinism check**: run twice, and results must be bit-identical. Then run on Linux and on the Windows build, and results must be identical.
3. A **no-look-ahead check**: run on prices cut off at bar t. Decisions up to t must not change.
4. A **state-bound check**: state stays under its declared size.
5. An **input check**: the part reads only declared inputs.
6. A **live-path check**: replaying its golden case through the robot runtime gives identical intents.

**When each check runs (rule 18).**
- During Phase 1, checks 1–5 run on the shared engine, golden cases included.
- Check 6 needs the robot host. It is switched on after the four-number gate, when the robot host is built (step 2.5).
- From then on, robot replay is required before any deployment.

A failed part is marked "refused" in the catalogue manifest. The chooser makes no ideas with it, and the robot refuses to deploy it.

### 2.5 New parts reach a running life, and the robot, without a restart

- **Search.**
  - The coordinator (chooser and store) holds no part code. It reads the catalogue that each worker build reports.
  - When a new build passes its checks, the coordinator replaces workers one at a time between batches. Workers keep no state between batches.
  - Before the switch is accepted, the new build re-runs a sample of 100 recent tests. Their rows must be **bit-identical**, which shows old parts are unchanged.
  - The life is never stopped.
- **Robot.**
  - A new `robot.exe` takes over at a safe moment, between seconds 20 and 40 of a minute.
  - The old process writes its state snapshot and exits. The new one loads it and continues.
  - A changed part is a new part version. Ideas already deployed keep their version until they are redeployed.

---

## Chapter 3. The shared input list

Parts may read **only** these inputs. One **input builder** (engine code, one copy) turns either feed into the same input frame. Adding a new kind of input is an engine change that needs a live supplier and a check. It is never a part change.

| # | Input | Backtest source | Live source | How it stays identical |
|---|---|---|---|---|
| 1 | M1 bid bars (open, high, low, close) | Dukascopy M1 archive | MetaTrader M1 bars through the bridge | One import rule for both: minutes with no ticks make no bar, so Dukascopy flat zero-volume bars are dropped. Prices are stored as integer points |
| 2 | Higher-timeframe bars (M5…D1) | Built from M1 | Built from M1 | **One aggregation function**, with broker-time day and session boundaries for both feeds. Broker time is UTC+2, as recorded in section 3. Any daylight-saving shift is read from the terminal and the versioned calendar table (input 5), never assumed. The robot does not use MetaTrader's own higher-timeframe bars |
| 3 | Spread per bar, plus a **feed type** flag | Archive per-bar column; feed = archive, so 0 means missing | Broker bar spread; feed = broker, so 0 is real | The cost part reads both. It applies the flat 0.3 only when feed = archive and spread = 0 |
| 4 | Tick volume per bar | Archive volume column | Broker tick volume | Same field and type. The scales differ between feeds. This is a known feed difference, reported in the two-feed comparison like price |
| 5 | Bar time (UTC and broker time), session and daylight-saving calendar | Calendar table | Same table | One table, versioned |
| 6 | News calendar events (time, currency, importance) | Calendar store, history | The bridge reads MetaTrader's calendar and archives it daily into the same store | Same format and version. Live freshness is checked every 5 minutes. If it is stale, ideas that read news make no new entries, and the owner is alerted |
| 7 | GBP conversion rates | Derived from conversion-pair closes at the bar time | Same derivation from live closes | One function. The archives must include the GBP crosses (owner check on input 1) |
| 8 | Contract specs (digits, point, contract size, volume minimum and step) | Specs snapshot | Read from the terminal at start and daily | A daily difference check; a mismatch alerts |
| 9 | Cost policy (commission $7 round trip in each pair's pips, slippage 0.1 + 0.3 + 0.0, rollover table) | Cost policy file | Same file | Versioned; changes need the owner's yes |
| 10 | Account values for sizing (balance and equity in GBP) | Simulated account | Broker account | Same field. Replay and the daily match backtest (8.3) read the robot's recorded account values, so sizes are compared at equal balance |
| 11 | Own position view (this idea's open trades and orders) | Simulated broker | Reconciled broker state | Same structure |

**Check (exam "Same inputs live").**
- The robot records every input frame it hands to parts.
- A replay feeds the recorded broker bars through the backtest input builder and compares frames field by field.
- Any missing or different input fails that part.

---

## Chapter 4. Flat work

Every activity in a round, with its cost:

| Activity | Cost per round | Depends on history? |
|---|---|---|
| Choose 1,000 settings | 4 epochs × (draw 10,000 idea weights ≈ 1 ms + 250 proposals × ~10 µs) ≈ 15 ms, for the provisional chooser. The 15 ms estimate assumes four full epochs. Charge one idea-weight draw per idea per issued epoch. Free-count index updates add under 5 µs a pick with a warm cache (**predicted**, 7.6). Free-rank draws after eight rejected proposals are bounded by key width (7.1). Every configuration's elapsed chooser time per issued pick is measured at 10⁴, 10⁶ and 10⁷ tests in step 1.5a, including index updates and cold I/O waits, and nearly exhausted grids. Growth over 20% from 10⁶ to 10⁷ disqualifies it (7.6); the 10⁴ reading is reported, not gated | No: per-idea state is fixed-size |
| Repeat check | 1,000 filter lookups ≈ 0.1 ms. Each positive is confirmed in the open runs or in one index partition of at most 1 MB | No: the filter is fixed, and partitions are split at 1 MB |
| Run 1,000 backtests | Chapter 0 | No: only the practice window, which is fixed |
| Update the chooser | 1,000 × O(1) updates of the idea's state | No |
| Write results | Write one compressed block and perform one epoch fsync per issued epoch (with four full epochs: 4 blocks, about 1 MB) | No: append only |
| Fold index keys | At each checkpoint, the new keys (at most 10,000) are folded into their partitions. Only touched partitions, each at most 1 MB, are rewritten. Each partition generation is sealed at the checkpoint, and keys arriving later go to the bounded local deltas (5.2). Measured in step 1.2 | No: bounded by keys per fold and partition size |
| Checkpoint | Dirty pages only, every 10 rounds. 10,000 tests touch at most 10,000 ideas: 90 MB chooser + 180 MB warm-rule states + about 9,300 filter pages × 4 KB ≈ 37 MB, so at most ≈ 307 MB (≈ 60 MB at 847 ideas). This takes ≈ 0.3 s at 1 GB/s | No |
| Metrics for the picture | One fixed-size sketch per round (~2 KB) | No |

**What never happens in a normal round:**
- re-reading past rows;
- replaying history;
- rebuilding indexes;
- scanning "all results";
- a full re-check after an interrupted round. There is no "round" state to re-check, because work is committed in epochs of up to 250 tests.

**The only history scans are explicit, counted jobs:**
- a switch to a scoring rule that is not warm (Chapter 6). This job pauses new epochs until it commits, so no old-rule pick is issued after the switch;
- proof re-runs for good results, at low priority beside the search;
- later-year grading of new candidates only (Phase 2), at low priority beside the search.

**Flat with ideas.** The chooser's idea draw is linear in ideas. 10,000 ideas take about 1 ms an epoch, and 30,000 about 3 ms. Both are invisible in a 15 s round.

**Restart is flat.** Snapshot size is fixed, and the journal tail to replay is at most 10 rounds (Chapter 10).

---

## Chapter 5. Memory and disk budgets

### 5.1 Memory at three depths (search server, private memory plus sealed shared prices)

| | Round 1,000 (1 M results) | Round 20,000 (20 M results) | 50 M results |
|---|---|---|---|
| Qualification world (847 ideas, 7 pairs): normal / peak | 0.69 / 1.21 GB private + 0.42 GB prices | Same | Same |
| Full scale (10,000 ideas, 28 pairs): normal / peak | 0.94 / 1.46 GB private + 1.67 GB prices | Same | Same |

The figures are the same at every depth because nothing is sized by depth.
- The filter (290 MB) is preallocated and written through once at start, so it is resident from the first round. It is never enlarged.
- At 847 ideas, the chooser is 8 MB and the warm rules 15 MB, instead of 90 MB and 180 MB.

How memory is measured and kept flat:
- **What is measured:** the sum over all processes of private memory plus shared memory, plus kernel dirty pages. Clean file cache is reported beside it, not inside it.
- **Allocation:** each worker batch uses an arena that is freed in one go, so fragmentation cannot creep.
- **Predicted growth:** under 2 MB per 1,000 rounds.

### 5.2 What each backtest keeps, for how long, and where

| Item | Content | Kept | Where |
|---|---|---|---|
| Summary row | Chapter 6 | Forever | Result store, main machine |
| Pick record | Serial, idea, settings (30 B) | Forever | The exact tested-setting index (below). It is kept apart from the rows, so a damaged row block can be re-run exactly |
| Rule scores | 4 B per offered rule (6 rules) | Forever | Score columns |
| Trade sketch | 64-byte b-bit MinHash (64 × 8-bit buckets) | Forever (in the summary row header) | Result store, main machine |
| Trade list | Full trades | Good results only, in a ring capped at 3 GB, best scores kept | Proof ring |
| Anything else | Not kept | — | Reproduced by deterministic re-run |

**The exact tested-setting index (it holds the pick journal).**
- **Layout.** Every pick record is kept in an index partitioned by idea and settings range.
  - Each partition is a sorted, checksummed file.
  - A partition that passes 1 MB is split in two. A lookup therefore reads one partition of at most 1 MB at any depth.
- **New keys.** New keys, committed and outstanding, wait in open runs inside the fixed write buffers (0.4). These open runs are the bounded local deltas. At each checkpoint they are folded into their partitions (Chapter 4).
- **Fixed resident cache.** The 290 MB already-tested filter sits in front of the index.
  - It holds every committed and outstanding key and is never enlarged.
  - A filter negative needs no read.
  - A positive is confirmed in the open runs (local deltas) or in its partition before the pick is issued or skipped.
- **Damaged rows.** A damaged row block is re-run from its pick records, found by serial.
- **Sealing.**
  - Seal each partition generation at checkpoint.
  - Route later writes to bounded local deltas.
  - Verified sealed generations remain eligible to move regardless of recent access (5.5).
  - Stream cold partitions and rows through the 2 GB staging budget.
- **Measured timings.** Lookup and restart time with cold partitions are measured: steps 1.2 and 1.3 locally, step 2.13 when moved.

### 5.3 Proof-keeping options (owner's choice; default B)

| Option | Kept per test | Disk a round | Disk at 50 M | Notes |
|---|---|---|---|---|
| A. Summary only | Row, plus reproducibility (data hash, build hash, settings) | 0.92 MB | 55 GB | A trade list is rebuilt on demand in about 0.1 s per test |
| **B. A, plus trade lists of good results (3 GB ring)** | A, plus ~2% of tests × ~5 KB | **1.02 MB** | **58 GB** | Default. Proof re-runs also check determinism: the row must match bit for bit |
| C. A, plus a daily equity series for every test | +~2 KB | ~3.0 MB | ~158 GB | Meets the must; fails the 60 GB stretch |
| D. Full trade list for every test | +~60 KB | ~60 MB | ~3 TB | Fails the must (old behaviour) |

### 5.4 Disk totals on the main machine

| Item | Round 1,000 | Round 20,000 | 50 M results | 150 M results |
|---|---|---|---|---|
| Rows | 0.82 GB | 16.4 GB | 41.1 GB | 123.3 GB |
| Exact index (pick journal), score columns, logs | 0.07 GB | 1.4 GB | 3.7 GB | 11 GB |
| Free-count index (~24 B a test, **predicted**) | 0.02 GB | 0.5 GB | 1.2 GB | 3.6 GB |
| Proof ring (cap 3 GB) | 0.1 GB | 2 GB | 3 GB | 3 GB |
| Prices: 28 pairs, 2003–2026, 20 B a bar | 5 GB | 5 GB | 5 GB | 5 GB |
| Two snapshot generations | 1.2 GB | 1.2 GB | 1.2 GB | 1.2 GB |
| Builds, staging | 3 GB | 3 GB | 3 GB | 3 GB |
| **Total** | **≈ 10 GB** | **≈ 29.5 GB** | **≈ 58 GB** | **≈ 150 GB** |
| Temporary peaks (new score column, top-up staging, build) | +2 GB | +2 GB | +2 GB | +2 GB |
| Move staging (Phase 2, only while moving; 5.5) | +2 GB | +2 GB | +2 GB | +2 GB |

**Robot data (not in the columns above).**
- The robot ships its journals, recorded broker bars (deployment warm-up bars included), recorded account frames and deal costs every day.
- They come to about 3–11 MB a day, or at most about 4 GB a year.
- They are kept on the main machine in a robot-archive area capped at 20 GB (5.6). Older sealed packs move off the machine by 5.5, and nothing is deleted.
- This adds at most 20 GB, so the 150 M total stays at about 170 GB, under the 200 GB must.

### 5.5 Moving data off the machine (designed now, built in Phase 2, not needed below about 150 M results)

- **What can move.** Sealed items only. Each is immutable, already compressed and carries a checksum:
  - sealed index partition generations (these hold the pick journal). A verified sealed generation remains eligible to move regardless of recent access;
  - sealed result segments, about 190 MB each;
  - sealed score-column segments;
  - sealed luck-ledger segments. The ledger's chain head stays local.
- **When it moves.**
  - Moves run before the local watermark, from 170 GB used, ahead of the 190 GB pause (5.6).
  - A fixed resident cache always stays local: the filter, the snapshot, the open runs (the bounded local deltas) and the newest segments.
- **How it moves.**
  1. Items are packed into 1 GB packs with a manifest of hashes.
  2. Packs are copied to cheaper storage (a second disk or object storage).
  3. The copy is read back and verified.
  4. Only then is the item marked "cold" in the life manifest.
- **Staging.** Packing and bringing back use at most 2 GB of staging. Cold partitions and rows are streamed through this 2 GB staging budget. It is budgeted inside 200 GB (5.4).
- **What is kept locally.**
  - The local copy is released only after the copy is verified, and only as the move line requires.
  - Cold rows are needed only for cold-rule switches and re-runs. They are streamed back through the 2 GB staging budget, and that time is added to the job.
  - A cold index partition is fetched through the 2 GB staging budget when a possible repeat needs confirmation, or when a checkpoint must fold new keys into that partition.
  - The life keeps running throughout.
- **Bringing it back.**
  - Packs are streamed back through the 2 GB staging budget, verified on the bytes actually read, then used.
  - The stated time is **under 1 hour for everything at 50 M results**. About 45 GB at 100 MB/s takes about 7.5 minutes, and one pack takes about 10 s.
- **Measured.** Lookup time and restart time with cold partitions.
- **Reporting.** Monthly bytes moved are reported.

### 5.6 Hard limits (exam "Limits")

Limit handling and the Limits exam are built and run in Phase 2 (step 2.11). Only a specific limit check that blocks a named Phase 1 test is brought forward.

| Limit | Value | Scale target | At 80% | At 100% |
|---|---|---|---|---|
| Already-tested filter capacity | 160 M tests | 50 M must, 150 M stretch | Alert | The filter is not enlarged. Its false-positive rate rises, and every positive is confirmed in the exact index, so memory stays fixed. Reported, never a stop |
| Exact index partition size | 1 MB | — | — | Split in two |
| Test serial | 2⁶⁴ | — | — | Never reached |
| Ideas | 65,536 slots preallocated | 10k / 30k | Alert | New ideas queue; the search continues |
| Parts | 65,536 ids | 300 / 900 | — | — |
| Settings per idea | 32 dimensions | — | — | A part exceeding it is refused at check |
| Months per summary | 255 | 96–108 | — | — |
| Warm rules | 4 | — | — | Extra rules are cold (rebuild on switch) |
| Proof ring | 3 GB | — | — | The ring replaces the lowest score |
| Disk used by the life | Warn at 150 GB; moves begin at 170 GB (Phase 2, 5.5); decision at 180 GB; new tests pause at 190 GB (safe) | 200 GB | Alert | Pause, never a crash |
| Memory | Background jobs pause if free memory falls under 1 GB | — | — | The search continues |
| Robot archive on the main machine | 20 GB | — | Alert | Oldest sealed packs move off the machine (5.5); nothing is deleted |
| Robot: bars kept per terminal chart | 50,000 | — | — | Older bars are not loaded; warm-up reads broker history |
| Robot: shared lookback ring | Longest declared lookback per pair and timeframe (2,000 bars planned, 4.5 MB) | — | — | A longer declared lookback enlarges the ring at the next takeover; reported |
| Robot: pending orders and open positions | Broker caps: 200 pending; the position cap is measured in step 2.9 | 114 / 300 ideas | Alert | The lowest-ranked new entries are skipped, counted as "cap" misses, and alerted (8.4) |
| Robot: trade ID counters | 64-bit; 1,000 ids reserved per fsync | — | — | Never reached |
| Robot server disk | Ship journals when free space is under 5 GB; alert under 2 GB | — | — | The current journal and state are never deleted (8.6) |

---

## Chapter 6. Scoring rules

### 6.1 A rule is a part

A scoring rule is a part of kind "score", written once in one file. It declares:
- the summary fields it reads;
- optionally, a small **observer**: a streaming step rule that runs inside future backtests and adds at most 64 bytes to their rows;
- its "good" line and its pass mark, fixed before the run;
- its trade-count floor.

How rules are added and chosen:
- Adding a rule means adding the file. It appears in the rule setting at once.
- The owner chooses the active rule as a life setting.
- Offered from day one: net profit, Sharpe (the default, with a 50-trades-a-year floor and partial credit), final balance, profit against drawdown, straight-equity R², and the old score rule.

### 6.2 The kept summary (each backtest)

**Values are fixed-point integers.** Equity values are stored as **log-equity relative to the start**, so monthly values add up.

- **Header:**
  - idea id, settings (grid indices), part-version set, data-snapshot id;
  - totals: trades, wins, gross win, gross loss, longs, shorts;
  - the ending balance, as one 64-bit value in the simulator's native money precision (8 B). The starting balance is pinned in the test configuration;
  - an exact-trade hash and a 64-byte b-bit MinHash sketch (64 × 8-bit buckets), so near-copy filtering works across any summary-computable switch with zero re-runs.
- **Per month, 7 values** (zigzag variable-length integers, then column compression):

| Field | Unit | Typical size |
|---|---|---|
| Month log-return (the sum of daily log-returns) | 1e-5 | 2 B |
| Sum of squared daily returns | 1e-9 | 3 B |
| Sum of squared negative daily returns | 1e-9 | 2–3 B |
| Lowest equity in the month (relative to month start) | 1e-5 | 2 B |
| Highest equity in the month | 1e-5 | 2 B |
| Largest drawdown inside the month | 1e-5 | 2 B |
| Trades closed | count | 1 B |

**Size.**
- The months: 96 × about 15 B = 1.45 KB raw, about 0.7 KB compressed.
- Adding the header (about 70 B), the 64-byte sketch and the 8-byte ending balance gives a row of **about 0.82 KB** (≈ 822 B).
- The resolution is confirmed against input 3's formulas before Phase 1 freezes.

**Score of record.**
- The scoring part computes each score from retained observations or, when insufficient, from replay. The score is stored against the original serial.
- The independent check (Chapter 14) uses a separately written reference scorer in the owner-side exam tools, on the same stored rows. It never makes decisions and never serves the backtester, search or robot.
- The golden-case check compares the score of record with the reference pack at the pack's stated precision.

### 6.3 Which rules the summary supports with zero re-runs

| Rule | Supported? | How |
|---|---|---|
| Net profit, final balance | Yes, exact | The ending balance is stored in the simulator's native money precision, and the starting balance is pinned in the test configuration. Final balance reads the ending value. Net profit subtracts the starting value. A 64-bit ending value adds 8 bytes per row, or 0.4 GB at 50 million tests, before compression |
| Sharpe on daily returns, full window or any month-aligned block | Yes, exact | Daily mean and variance from the monthly sums (number of trading days fixed by the calendar) |
| Sortino (daily) | Yes | Sum of squared negative daily returns |
| Max drawdown, and profit against drawdown (Calmar-style) | Yes, exact | Overall drawdown = the largest, over months, of either the month's own drawdown or the earlier peak minus this month's lowest point. A drawdown crossing months has its peak in an earlier month and its trough in this one |
| Worst 2-year block, block floors | Yes | Months aligned |
| Trades a year, floors and partial credit | Yes | Monthly trade counts |
| Profit factor, win rate, average trade | Yes | Header totals |
| Equity R² on month-end equity (96 points) | Yes | Month-end series |
| Equity R² on **daily** equity, time-under-water by day, tail measures on daily returns, anything per trade | **No** | Needs every original scored, with a replay of each original whose retained observations are insufficient (6.4, item 6), or an observer for future tests |

### 6.4 Switching mid-life

1. **The switch is an event in the journal.**
   - Finish outstanding epochs and freeze the last committed serial.
   - Discard unissued picks.
   - Picks up to the frozen serial used the old rule. The first epoch issued after the commit uses the new one.
   - A kill mid-switch replays the same way.
2. **Every original row keeps a trade-overlap signature.**
   - This is the 64-byte b-bit MinHash in its header (6.2).
   - Its bytes are charged to the storage budget (0.5, 5.4).
   - Near-copy filtering can therefore be rebuilt for any rule with zero re-runs.
3. **A warm rule switches by activating a complete warm state.**
   - Every offered rule (6 at life start) is scored into its own score column as each row is written, at about 1 µs each.
   - The active rule and 3 warm rules each keep their own complete rule-dependent per-idea chooser state: elites with their sketches, good-counts, score histograms, the density model's good histograms, inert maps and best scores. The rule-independent parts (test counts, all-results histograms) are shared.
   - Activation is a pointer change (under 1 s), committed together with the ranking from the score columns. Then the first new epoch is issued.
4. **A summary-computable rule that is not warm switches by one rebuild.**
   - Rebuild the new ranking and all rule-dependent chooser state in serial order through the frozen serial. Each idea's rows are taken in serial order, with ideas spread over 11 cores.
   - The rebuild scores every row and replays its updates to elites (with sketches), good-counts, score and density histograms, inert maps and top lists, exactly as the chooser would have made them.
   - The read is 41.1 GB at 50 M rows: about 27 s on NVMe, about 77 s on SATA SSD.
   - The rebuild work takes about 5 s of CPU over 11 cores and overlaps the read. It uses 160 MB of memory.
   - If rows have moved off the machine, they are streamed back through the 2 GB staging budget (5.5), and that time is added.
   - Commit the ranking and the chooser state together, then issue the first new epoch.
   - No epoch is issued between the freeze and the commit. The round containing a cold switch therefore takes about 42 s on NVMe and about 92 s on SATA.
   - **Zero backtests run.**
5. **Verification.** Rankings and next picks are verified against independent scoring of the same history (Chapter 14).
6. **A rule needing observations that were not kept:**
   - For every original test, use its retained observations if sufficient. The rule's observer runs in all future tests, so their observations are retained.
   - Otherwise replay the original with its original prices, settings and build.
   - Attach the new score to the original serial, in the rule's score column. Originals are never changed.
   - Count each replay separately from chooser repeats. Chooser repeats are zero by construction.
   - Once every original has a score: through the frozen serial, rebuild all rule-dependent chooser state from the new scores and stored sketches in serial order. Commit ranking and state together before issuing picks.
   - A subset study leaves the active rule unchanged.
   - At 50 M results, replaying every original takes about as long as the original search: about 9 days at the predicted 5.7 M a day with all workers.
7. **Nothing is lost.** The filter, the index, every row and every count stay. Only the per-rule views change.

### 6.5 Switches and the luck line

The **luck ledger** is an append-only file with a hash chain. It records:
- every test, split into chooser tests and re-runs;
- every rule switch, including returns to a previous rule;
- every later-year look;
- every study.

**How switches count.**
- A switch adds one "look" entry.
- The luck line uses input 5's owner-approved adjustment. Its inputs count every test (re-runs included), every switch (returns to a previous rule included) and every later-year look.
- **Proposed default, for the owner to confirm:** effective trials = all counted tests, re-runs included, × (1 + the number of rule switches in this life). Every switch, including returning to an earlier rule, therefore raises the luck line. Later-year looks enter the adjustment as input 5 specifies.
- **Check:** with the test count held fixed, each additional switch advances the luck line.

---

## Chapter 7. Learning

### 7.1 How the chooser picks

**What is decided, and what stays open until step 1.5a.**
- **Decided on the evidence:**
  - The chooser has two levels, both with bounded per-idea state.
  - **Excluded:**
    - Optuna's checked history-dependent paths, including the history-refitting GP surrogates GPSampler and BoTorchSampler;
    - any implementation that refits a model on all past observations.
  - **Not excluded by name, because the evidence does not support it:**
    - HEBO-specific scaling is unmeasured;
    - the Ax-specific bound is unsupported;
    - BOHB's per-pick growth is unsourced. BOHB is parked until a cheap fidelity is validated (Appendix B).
  - The evidence is in 7.7.
- **Open:**
  - Which idea-layer rule to use: discounted Thompson sampling, TS-UCB, greedy, or uniform.
  - Which within-idea searcher to use: the fixed card, or the `parzen` performance preset.
  - Whether the 10% exploration floor is used, or none.
  - The evidence cannot settle these. A pre-registered head-to-head on made-up landscapes decides them by testing every combination (7.6).
  - The chooser is frozen in step 1.5b, before any real benchmark seed runs.
- **Provisional chooser:** discounted Thompson sampling plus the fixed card, with the 10% floor (configuration T–card–10%, below). Every prediction in Chapter 11 is for it.

**Epochs.**
- Work is issued in nominal epochs of 250 slots. Each idea is capped at 12 picks per nominal 250-slot epoch (Level 1). When the cap prevents filling an epoch, the epoch issues fewer picks, and the round carries across additional epochs until 1,000 picks are issued or all grids are exhausted.
- Picks for epoch e+2 are computed when epoch e−1 is complete, from all committed results up to e−1.
- Random numbers come from a counter-based generator keyed by (life seed, epoch, slot, purpose).
- **Picks are therefore a pure function of seed and committed results**, whatever the timing.

**Level 1: which idea (90% of issued picks).** The provisional rule is discounted Thompson sampling with Gaussian posteriors (the discounted-TS form).
- **What each idea keeps:**
  - a discounted test count, a discounted sum of rewards and a discounted sum of squared rewards. A test's reward is 1 if its result is good under the active rule and 0 otherwise. Old tests fade with a half-life of 2,000 of the idea's own tests, so worked-out neighbourhoods fade;
  - a 64-bin score histogram;
  - its best score.
- **The draw.**
  - Once per epoch, draw one value for each idea from its Gaussian posterior on its chance of "good".
  - Clamp each draw to [0,1], then multiply it by the idea's estimated chance of beating the current global top-100 line.
  - **One draw per idea per epoch, not per pick.** Drawing per pick would cost 10,000 draws a pick at 10,000 ideas. Drawing per epoch costs about 1 ms for 250 picks.
- **Filling the slots.**
  - Slots go to eligible ideas with remaining capacity, in proportion to these values, with each idea capped at 12 picks per nominal 250-slot epoch.
  - When their weights sum to zero, the draw is uniform among them.
  - If the cap prevents filling the epoch, the epoch issues fewer picks, and the round carries across additional epochs until 1,000 picks are issued or all grids are exhausted.
- **New and exhausted ideas.**
  - New ideas start with a mildly optimistic prior.
  - Each new idea has introductory tests reserved, up to the lesser of 50 and its legal grid size.
  - Exhausted ideas (no free legal settings left) are excluded.

**Idea-layer challengers.** These use the same per-idea state, the same 12-pick cap per nominal epoch, the same fade, the same introductory reservation and the same unused-setting rule. Section 7.6 picks one.
- **U, TS-UCB.** As specified in the TS-UCB paper (arXiv 2006.06372): Thompson draws plus an optimism term for under-tested ideas. It is computed from the same discounted statistics, with draws taken once per epoch. Its sample count is fixed in the pre-registration.
- **G, greedy.** Ideas are weighted by their discounted posterior mean times the top-100 chance, with no random draw. Like every idea rule, it is run both with and without the 10% floor (7.6).
- **C, uniform.** Ideas are drawn uniformly. This is a reference that shows whether the idea layer adds anything.

**Level 1b: exploration floor (10% of issued picks; switched off only if a 0%-floor configuration is frozen).**
- At 10%, reserve every tenth issued pick for uniform exploration among eligible ideas with capacity. Carry the count across epoch boundaries.
- Each such pick is a uniform random idea with uniform random untested settings.
- This keeps every idea alive, and it is a continuous internal random baseline.

**Level 2: which settings inside the chosen idea (provisional: the fixed card).**

| Method | Share | What it does |
|---|---|---|
| Neighbour moves | 50% | Pick one of the idea's 32 elites, weighted by rank but not only the best. Move 1–2 settings by 1–2 grid steps. Step size grows in a setting where moves keep giving identical trades |
| Density model | 35% | For each setting, compare a histogram of good results with a histogram of all results. Draw 24 candidates from the good one, and keep the one with the highest good-to-all ratio |
| Random inside the idea | 15% | Uniform over untested settings |

**Unused settings (all configurations).**
- **Checking.** Every proposal method checks its proposal against the repeat filter (7.2). This covers neighbour moves, the density model, random picks, the floor and `parzen`.
- **After eight rejected proposals,** a uniform rank is drawn among the free legal settings.
  - The rank is resolved using free counts in a fixed-key-width disk radix index.
  - Outstanding picks are reserved atomically.
- **Bounds.** Traversal is bounded by key width. Resident pages are bounded by a fixed cache (0.4).
- **Cost.** Index updates and cold I/O waits are charged to the elapsed chooser time per issued pick in the cost runs (7.6), nearly exhausted grids included.

**Within-idea challenger P: the `parzen` performance preset, windowed.**
- **Setup.** Each idea gets its own `parzen` study over its grid settings. The preset supports integer, categorical and conditional settings.
- **Keeping memory flat.**
  - The preset's estimator is bounded, but its raw trial log grows linearly.
  - So each idea keeps a shared 224-test ring of its latest tests. Each entry holds 32 B of settings plus the scores of the 4 warm rules (the active rule plus 3), so the ring is about 11 KB.
  - Each of those 4 rules keeps its own 32 elite settings and scores and its own exact windowed study state.
  - Every 256 of the idea's tests, the active rule's study is rebuilt from its 32 elites plus the 224-test ring, told in serial order.
  - Each warm rule's study is rebuilt at the same boundaries from that rule's own 32 elites plus the ring.
  - This lives in the chooser state, at about 15 KB per idea plus the study states. All of it is charged to the memory budget (0.4).
- **Determinism.**
  - The seed comes from the counter-based generator, keyed by (life seed, idea, rebuild number).
  - `parzen` is deterministic for a fixed seed, configuration, search space and observation order, so picks stay a pure function of seed and committed results.
- **What it replaces.** Under P, `parzen` makes every steered within-idea proposal. These stay unchanged: the introductory tests, the exploration floor, the elites (kept for near-copy checks) and the repeat filter.
- **Repeats.** A proposal that is an exact repeat is rejected, and the next proposal is taken. After eight rejected proposals, the unused-setting rule above applies.
- **Rule switches.**
  - A warm switch activates that rule's maintained study, built from its own 32 elites plus the ring in serial order.
  - A cold switch, whether summary-computable (custom rules included) or replay-based, works through 6.4 item 4 or item 6, with zero summary re-runs:
    1. For each idea, scan its rows from its first test to its last test N, in serial order, under the new rule. This updates the new rule's 32 elites and the 224-test ring as the scan goes.
    2. Take the last rebuild boundary B, which is N rounded down to a multiple of 256. Build the study from the elites and ring as they stood at B, using an empty study if B is 0. The study is seeded by (life seed, idea, B ÷ 256). Then tell it tests B+1 to N in serial order, before the commit.
  - Before activation, the next picks are verified against an independent replay.

**Why this tests near good results (provisional card).**
- The old search sent 0.36% of a good idea's later tests to close neighbours.
- Those neighbours were good 28.9% of the time, against 2.34% elsewhere.
- Here **about 45% of all tests** (90% steered × 50%) are neighbour moves around elites.

**Pair independence (rule 4).** No chooser state is shared across ideas or pairs. Each pair is optimised on its own.

### 7.2 Repeats and near-copies

- **Exact repeat:** the same idea, the same part versions and the same settings.
  - Before a pick is issued, it is checked against every committed and outstanding key.
  - The check goes first to the resident filter. On a positive, it goes to the open runs or the key's index partition (5.2).
  - The filter has no false negatives, and every positive is confirmed exactly. **Exact repeats are therefore zero**, and no untested setting is skipped.
- **Near-copy, defined before the run:**
  - A good result is a near-copy if one of the idea's 32 kept elites has estimated trade overlap ≥ 0.90 and a score within 0.05. The overlap comes from the elite's in-RAM 64-byte b-bit MinHash sketch, with zero disk reads.
  - Overlap is the Jaccard index, estimated from 64-byte b-bit MinHash sketches (64 × 8-bit buckets) over entry bar time and direction.
  - Every row keeps its sketch (6.2), so this works the same after any summary-computable rule switch.
- **Handling copies:**
  - A near-copy never becomes a new elite and does not count as a unique good result.
  - If its trade hash exactly equals an elite's, the moved settings are marked "inert here" in the idea's 64-entry inert map. Later neighbour moves step over them.

### 7.3 New parts join with no restart

When a worker build adds a part, the catalogue generator makes new ideas:
- a new entry gets each pair × each timeframe × the standard exit and filter templates;
- a new exit or filter is added to the templates of existing entries.

The new ideas are appended to the preallocated idea slots as a journal event. They take part in the next epoch's draw. Within minutes they get their introductory tests: up to 50, never more than the legal grid size.

### 7.4 Later-year looks kept away from the chooser

- **Separate grader.** Later-year checks run in a separate **grader** process (Phase 2) under its own operating-system user. Only it can read the confirmation-year price files and its own outcome store.
- **Nothing flows back.** The coordinator has no code path that reads grader output, and the grader's files are not readable by the search user.
- **Studies.** Each grading batch is a **study**, registered in the luck ledger before results exist. Every look adds to the count.
- **Refusal.** The grader refuses to run if any study output exists without its ledger entry.
- **Use of outcomes.** They feed only the demo selection setting, never the chooser.

### 7.5 The learning picture, and what it will and will not show

**Main chart:**
- x = test number;
- grey dots = a fixed-size sample of all results;
- green dots = every good result;
- lines: best so far, and the 90th and 99th percentile per 10-round bin;
- a second axis with the share of good results per bin.

**Two side panels:** steered tests only, and exploration tests only. At 0% floor, omit the exploration panel. Steered and introductory tests can both score low.

**It will show:**
- the green cloud rising and thickening to the right;
- the 99th-percentile line rising;
- the share of good results rising in the steered panel.

**It will not show:**
- **A tight band at the top**, as a genetic optimiser gives. There are no repeats. With a 10% floor, the exploration tests keep low dots at every depth on purpose. At 0% floor, steered and introductory tests can both score low.
- **Endless rise in a finite catalogue.** In a finite world, the upper lines flatten when good neighbourhoods are used up, and rise again when new parts join. That is honest behaviour, not a failure.

### 7.6 Choosing the chooser: the pre-registered head-to-head (step 1.5a)

**Why a test, not a choice.** The evidence cannot settle three questions:
- **Discounted Thompson sampling against TS-UCB.** TS-UCB reported lower regret than Thompson sampling, but not on a problem like ours.
- **The fixed card against the `parzen` preset.** Neither has published learning results on a problem like ours.
- **Whether the 10% floor is needed.** Greedy did well with many options, but under a simplified model.

So the test decides, before the chooser is frozen.
- Every idea rule is tested with each within-idea searcher and each floor.
- Floors are compared with allocator and searcher held fixed.
- Every score in the test is a **made-up test score**, and every report on it says so first (rule 17).

**Pre-registration.**
- **What is committed.** Before the first run, the team commits this section, the landscape generator, every configuration's code, the analysis script and the seed list.
- **Ledger entry.** Their hash and the date go into the luck ledger as a comparison rule (exam "Fair comparisons").
- **No changes.** Nothing below changes after the first run.
- **Bugs.** If a configuration has a bug, the finding is reported. Fixing it starts a new pre-registration on fresh landscape seeds 41–70.

**The landscape (made up; ours).**
- **Ideas.** 10,000 ideas at the start. Each has 2–10 grid settings of 5–50 steps, and 30% of ideas have one conditional setting.
- **Scores.**
  - A score is a smooth seeded surface plus fixed noise taken from a hash of (landscape seed, idea, settings). The same settings always give the same score.
  - The scale is calibrated to section 5. About 2% of background tests are good (≥ 1.3). The ±1-step neighbours of a good result are good about 29% of the time.
- **Planted answers.**
  - 100 planted good answers sit in 50 ideas, scoring 1.8–2.3.
  - A planted answer counts as **found** when a test in its ±1-step box scores within 0.05 of its peak.
- **Synthetic trades.** Each setting has a synthetic trade set made by a hash. Settings in the same ±1-step box share at least 95% of their trades. The near-copy rule of 7.2 therefore runs unchanged.
- **Decoys.** 20 decoy ideas hold copies of planted answers with at least 95% trade overlap, scoring 0.05–0.10 below them.
- **Late arrivals.** At round 5,000, 1,000 new ideas join, which stands for new parts. 10 of them hold one planted answer each, for 110 in all.
- **Length.** 10,000 rounds of 1,000 tests, so 10⁷ tests a run.
- **Calibration.** Before the pre-registration hash, the generator is tuned on calibration seeds 101–105, never reused, until R's median final planted share is between 15% and 40%.

**Seeds.**
- **Learning runs:** landscape seeds 1–30. Every configuration and R run once on each landscape, with the same chooser seed for that landscape, so results are paired.
  - They use the same chooser and filter code as the search, with the exact index held in memory.
  - At most 12 runs go at once, within the server's RAM.
- **Cost runs:** landscapes 1–3, every configuration.
  - They run on the 12-core search server, using the real search core: filter, exact index, free-count index, epoch pipeline, snapshots and checkpoints.
  - The landscape stands in for the backtest worker.
  - They include ideas whose grids are nearly exhausted.
- **Separate seeds.** The landscape seed is always separate from the chooser seed.

**Configurations.** Each configuration is one idea rule × one within-idea searcher × one floor:

| Factor | Levels |
|---|---|
| Idea rule | T: discounted Thompson sampling (provisional); U: TS-UCB; G: greedy; C: uniform |
| Within-idea searcher | Card (provisional); P: windowed `parzen` |
| Exploration floor | 10% (provisional); 0% |

- **How many.** That gives 16 configurations.
- **What they share:** the epochs, pick lag, fade, 12-pick cap per nominal epoch, introductory reservation, unused-setting rule, repeat filter, near-copy rule and elites.
- **R, matched random:**
  - the same per-epoch budget;
  - uniform over the ideas present, late ideas included from round 5,000;
  - uniform untested settings;
  - never repeats.

**Measures.**
1. **Best score:** the best score so far ÷ the best planted score present, per 500-round block.
2. **Planted answers found, per 500-round block:** the cumulative share, and the new finds in that block. These are reported separately for the 100 original and the 10 late answers.
3. **Unique good results per test,** per block.
4. **Copies:** exact repeats, and the near-copy share of good results.
5. **Cost per pick** (cost runs): elapsed chooser time per issued pick, including index updates and cold I/O waits.
   - It covers the idea draw, the within-idea proposals, the repeat check, the state update and P's rebuilds.
   - It also covers the unused-setting rule's index updates and cold I/O waits, nearly exhausted grids included.
   - It is reported as the median and 99th percentile over the epochs ending at 10⁴, 10⁶ and 10⁷ tests.
6. **Memory** (cost runs): the chooser's private memory, filter included and clean file cache excluded, at 10⁴, 10⁶ and 10⁷ tests.
7. **Restart** (cost runs):
   - the time from program start to the first pick;
   - the picks after a kill at a random epoch, compared with an unkilled twin.
8. **Determinism:** 3 reruns of landscape 1 with the same seeds must give byte-identical pick streams.

**Statistical test.**
- **Primary measure:** the final share of planted answers found, at 10⁷ tests.
- **Each configuration against R:**
  - one-sided Wilcoxon signed-rank test, paired by landscape seed (n = 30);
  - Holm correction across all 16 comparisons with R, at a family-wise level of 0.01.
- **Floors:** for each idea rule and searcher, 10% is compared against 0% with allocator and searcher held fixed. The test is a two-sided Wilcoxon signed-rank test, paired by seed, at level 0.05.
- **Between configurations:** two-sided Wilcoxon signed-rank test, paired by seed, at level 0.05.
- **Where it runs:** in the owner-side exam tools, never in the running system.

**Pass line.** A configuration passes only if it is complete and meets all nine:
1. Median final planted share at least 1.5 × R's median, with a Holm-corrected p below 0.01.
2. Best-score fraction above R's on at least 24 of 30 seeds.
3. Median share of the 10 late planted answers found at least R's median, so no exploration is lost.
4. On at least 27 of 30 seeds, at least one new planted answer is found in every 500-round block, until 90% of the planted answers then present are found.
5. Exact repeats 0. Near-copy share of good results under 5%. R's share is reported, not gated.
6. Cost per pick at 10⁷ at most 1.2 × its value at 10⁶, for both the median and the 99th percentile. Median under 0.1 ms. The 10⁴ reading is reported, not gated.
7. Memory at 10⁷ at most 1.10 × memory at 10⁶.
8. Restart to first pick under 10 s at 11,000 ideas. Picks after a kill equal the unkilled twin's.
9. Byte-identical picks on all reruns.

**Decision rule** (fixed now; applied in this order):
1. **Qualify.**
   - Only complete configurations passing all nine lines qualify.
   - If none qualify, stop: nothing is frozen, and Phase 1 stops at step 1.5a.
   - The owner gets the tables and a yes/no decision. No real-seed run starts on an unproven chooser.
2. **Leader.**
   - Choose the highest-median passer as leader, breaking median ties by the precommitted order (step 3).
   - Retain the leader and any passer within 5% of it or indistinguishable from it by the specified paired test.
3. **Cost.**
   - Freeze the retained configuration with the lowest median deep p99 cost per pick (at 10⁷ tests) across cost seeds 1–3.
   - Break exact cost ties by T, U, G, C, then card before `parzen`, then 10% before 0%.
4. **No untested combination.** Every configuration runs on all 30 learning seeds and all three cost seeds. Every freeze is therefore of a configuration that met all nine lines there, and no confirmation seeds are needed.
5. **Freeze.**
   - The frozen chooser's code hash and settings go into the life config in step 1.5b.
   - From then on rule 8 applies: any change must give the same picks.
   - If the winner is not the provisional configuration (T, card, 10%), its Chapter 11 learning predictions are restated in step 1.5b with the same arithmetic, before any real seed.

**Predictions, written before the run.**
- **Card configurations (T, U, G and C, each at both floors):**
  - cost per pick about 15 µs median (Chapter 4: about 15 ms per 1,000 picks), flat within 5% from 10⁴ to 10⁷ tests;
  - chooser memory about 0.45 GB at 11,000 ideas (290 MB filter, 64 MB free-count cache, plus about 9 KB per idea), flat within 1%.
- **Free-count index:** free-count updates add under 5 µs to the median pick with a warm cache (**predicted**).
- **`parzen` configurations:**
  - no source states `parzen`'s pick cost, so the predicted band is wide: 20–500 µs, flat in windowed mode;
  - memory about 15 KB more per idea, plus `parzen`'s bounded estimator state for the active rule and the 3 warm rules.
- **Learning:**
  - T, U and G configurations pass. C configurations fail line 1, because uniform idea choice spreads tests over 10,000 ideas.
  - The evidence does not let us predict the order of T and U, of the card and `parzen`, or of the two floors.
- **Run time:**
  - the 8 card configurations and R take about 1 hour of the 12-core server (270 runs × 10⁷ × about 15 µs ÷ 12);
  - the 8 `parzen` configurations, at 500 µs a pick, take about 28 hours (240 runs × 5,000 s ÷ 12);
  - the 48 cost runs take about 3 hours at most. The 24 `parzen` cost runs dominate (24 × 5,000 s ÷ 12).

### 7.7 What is off-the-shelf and what is ours

| Piece | Source | Why |
|---|---|---|
| Idea layer (T, U, G, C) | Ours, about 50–150 lines each | The only checked bandit crate, `trashpanda` v0.1.0, has Thompson sampling. But it has one version, about 2.1K SLoC and no benchmarks, and it does not show seeded determinism. Our per-epoch, counter-seeded draws need neither. |
| Fixed card (neighbour moves, density histograms, random) | Ours | Nevergrad's discrete (1+1) is the published reference, but it is Python. The checked Rust archive crates (`elites` v0.1.0 with 374 SLoC; `symbios-genetics` v0.2.3) are early-stage and hold none of our sketches or inert maps. Rank weighting of elites is our card heuristic. The five-domain CMA-MAE comparison did not isolate parent weighting. |
| `parzen` performance preset (challenger) | Off-the-shelf `parzen` crate, release pinned at step 1.5a. The window wrapper is ours | Its README documents a bounded estimator, conditional settings and determinism. Its raw log grows, hence the window. Its maturity is README-level, with no published learning results. |
| Optuna and history-refitting surrogates | Not used | See the evidence list below this table. |
| Repeat filter and exact index | Ours (unchanged) | Framework trial stores re-read or hold all history. |
| Unused-setting rule (free-count radix index) | Ours | It must bound the search for a free setting by key width and a fixed cache (7.1). |
| Near-copy rule | Ours (unchanged) | No checked source supports a method to borrow. |
| Matched random baseline R | Ours | It must share our filter and epoch budget. |
| Wilcoxon and Holm | Off-the-shelf statistics package, in the owner-side exam tools | Never in the running system. |

**Evidence for the Optuna and surrogate exclusions.**
- **Supported:**
  - Optuna's scaling table: TPE is O(d·n·log n) and the GP is O(n³);
  - Optuna's 4.4 release notes: GPSampler and BoTorchSampler are O(N³);
  - RandomSampler is O(d+n);
  - issue #6777: pick time grew from 60 to 170 ms;
  - JournalStorage takes snapshots;
  - rustuna is history-dependent (trading 34–35).
- **Not supported, or not measured:**
  - HEBO is unmeasured (optimisers 30, partly supported);
  - the Ax O(n³) bound is not supported (optimisers 38);
  - BOHB's per-pick growth is unsourced (optimisers 43; bandits 31). BOHB is parked (Appendix B).

---

## Chapter 8. The robot

### 8.1 Layout on the Windows server

| Process | Role | Memory |
|---|---|---|
| MetaTrader 5 terminal, with the bridge Expert Advisor on one chart | Moves messages only. Polls every 250 ms. Sends each closed M1 bar for every subscribed pair, plus account, position, order and deal changes | 0.3–0.5 GB (maximum bars per chart capped at 50,000; only needed symbols subscribed) |
| `robot.exe` (Rust, Windows service) | Input builder, the runtime with the shared parts, order manager, recorder, health | 50 MB + ≤ 0.5 MB per idea |
| Watchdog (Windows service) | Restarts the robot and the terminal; reports | 10 MB |

The robot runs above normal priority. It has no idle work, because it is event-driven. Old robots spent 2.5 s in every 7.5 s redoing past work.

### 8.2 Light and fast

- **Per bar:** each idea makes one step call on its saved state. Total CPU a minute at 300 ideas is about 15 ms.
- **Shared bars:** the robot keeps a ring buffer of the longest declared lookback per pair and timeframe, shared by all ideas: 28 pairs × 5 timeframes × 2,000 bars × 16 B = 4.5 MB.
- **Deploying an idea:**
  - One warm-up run over its declared lookback, from broker history. Warm-up is never repeated.
  - State is saved every 15 minutes and restored on restart.
  - After a restore, only the bars since the snapshot are replayed. This is bounded, and checked against broker history.
- **Logs:** a compact binary journal (Chapter 11).

### 8.3 How it matches the backtester

- **Same code, same inputs:**
  - the same parts, input builder, cost part and sizing part;
  - the cost part reads feed = broker, so a 0 spread is charged as 0;
  - sizing is the tester's share of the account, converted to GBP and rounded to the broker's volume step, inside the sizing part.
- **Matching decision timing:**
  - Signals are computed at bar close, and a market order goes out within about 1 s. This matches the backtester's "fill at next bar open".
  - Stops and targets are placed **at the broker** as server-side stop-loss and take-profit, so they work even when the robot is down.
  - Trailing exits send stop modifications on each bar, as their part says.
- **The match is judged on the robot's own recorded broker bars.**
  - Each day, the search server extends one continuous backtest per deployed idea on those bars and compares trades under the declared tolerances.
    - That backtest starts from the same warm-up bars the robot used at deployment and is never restarted, so part state and open trades carry across days.
    - Its input 10 (balance and equity in GBP) is read from the robot's recorded account frames, not from a simulated account.
  - This removes the archive-against-broker feed gap.
  - The brief says 23 of the old 32 misses came from how the backtester modelled the live price. It is not yet known how many of those were feed gaps (removed here) and how many were intra-bar modelling (not removed). Step 2.6 classifies them on a recorded day (risk in Chapter 12).
- **Proposed match tolerances, for owner approval before recording:**
  - Pair each expected trade once by deployed idea, symbol, direction and originating signal bar.
  - Require equal rounded volume and both fill prices within 0.5 pip.
  - Entries and bar-close exits must fill within 5 s of the bar open the backtest fills at. Step 2.6 measures the real delay and may tighten this before sign-off.
  - Stop and target exits must fall in the same M1 bar as the backtest's exit, or the bar on either side.
  - Count late, missing, extra and out-of-tolerance trades as misses.
  - Report overall and on-time rates, decision misses and causes per timeframe over at least 1,000 trades.
  - Freeze the signed tolerances for the soak.
- **Known remaining differences are labelled:** rollover spread spikes, the order of prices inside a bar, broker slippage and swap. The broker's real costs are recorded beside the modelled ones on every deal.

### 8.4 Order safety

**Trade IDs never run out.**
- Each deployment gets a **deployment id** from a persisted 64-bit counter, used as the MetaTrader magic number.
- Each order intent gets an **intent id** from a second 64-bit counter, written in the order comment as 13 characters.
- Counters are reserved in blocks of 1,000 with an fsync. After a crash, unused ids are skipped, never reused.
- 2⁶⁴ ids will not run out.

**Write-ahead journal.** Every intent is written and fsynced as SENDING before the request leaves.

**Intent states.** Every waiting state has a timeout, so nothing can stay stuck.

| State | Meaning | Next |
|---|---|---|
| SENDING | Journaled; the request is leaving | ACCEPTED or REFUSED, or UNKNOWN after 5 s with no reply |
| REFUSED | The broker's return code is an explicit refusal | The idea is freed, and the signal waits for the next bar. **Never resent** |
| UNKNOWN (silence) | **Not treated as a refusal** | Reconcile: search orders, positions and deal history for this intent id every 2 s |
| Found | The order or position exists | Adopt it. A late fill is managed under the idea's exit rules and labelled |
| NOT FOUND after 2 minutes of connected, synced history | The request never executed | Closed as "not sent". If it appears later anyway, it is adopted and managed by policy: an entry past its bar window is closed and labelled |

- **Never sent twice.** An entry intent belongs to one bar. A new entry is only ever a new bar's signal, which is a new intent id.
- **Stop protection:**
  - A stop change is sent only if it is tighter than the broker's current stop, read back just before sending.
  - Each pass, reconciliation finds any open position without a stop and attaches the computed one at once.
  - If that price is already crossed, the position is closed at market and labelled.
- **Order caps:**
  - The robot counts its pending orders and positions against the broker caps. The pending cap is 200; the position cap is measured on demo in step 2.9.
  - Near a cap, it places no new pending entries for the lowest-ranked ideas. It counts each as a miss with cause "cap", and alerts.
  - Above about 200 ideas, a second account is an owner decision.

### 8.5 Late bars and downtime

- **Late line.** The design declares 2 s as its late line. A bar counts as late if the robot acts on it more than 2 s after it closes, or never reads it. This is stricter than the brief's 15 s.
- **Lateness** is measured with the wall clock read at the moment the robot reads the bar, against the bar's close time.
- **Clock accuracy.**
  - The clock is synchronised to an internet time server.
  - The robot checks its own offset every 10 minutes, and checks it against broker tick times every minute.
- **Entries.** An entry is sent only for a bar read within the **2 s** late line.
- **Exits.** Exits are never skipped. An exit signal found late, for example after downtime, is sent at once and labelled.
- **After downtime.** Strategy state catches up over the missed bars from broker history, **with no entry sent for any bar older than 2 s**.

### 8.6 Recovery

| Cause | Detected by | Action | Trading again |
|---|---|---|---|
| 20 s terminal drop (pipe breaks) | Robot, at once | Freeze decisions. On reconnect, reconcile everything since the last known deal ticket and resolve every UNKNOWN | About 10 s after the link returns |
| Broker connection loss (terminal up) | Bridge connection flag, 1 s | Freeze; reconcile on reconnect | About 30 s after reconnect |
| Frozen terminal | Missing bridge heartbeat for 30 s | Watchdog kills and restarts the terminal (auto-login with the saved, owner-entered login), then reconcile | About 2 minutes |
| Reboot | Windows auto-logon of a dedicated user; the scheduled task starts the terminal; the services start the robot and watchdog | Restore snapshot, catch up, reconcile | About 3 minutes from power-on |
| Robot crash | Watchdog | Restart, restore, reconcile | About 15 s |

**Disk pressure on the robot server.**
- Free space is checked every 10 minutes.
- Under 5 GB, journals older than 2 days are compressed and shipped to the search server's capped robot archive (5.4, 5.6). The local copy is released only after a verified copy exists there.
- Under 2 GB, an alert.
- The current journal and state are never deleted.

**Clock error.**
- Over 0.5 s, an alert.
- Over 5 s, no new entries until it clears.

**Persistent failure.** If any failure stays uncleared for 15 minutes after automatic fixes, one alert is sent. It also appears in the morning summary (Chapter 15).

---

## Chapter 9. Data upkeep

**Daily top-up (search server, idle priority, 02:00 UTC).**
1. Download every missing day of Dukascopy M1 bid and ask for every pair, from the last day held up to the previous day.
   - Normally this is one day.
   - After a stop or an outage, it is the whole gap, starting after the separately held August–November 2026 data.
   - The spread column is computed from bid and ask. 0 is written when ask is missing.
2. Validate: gaps, duplicates, and spikes against the robot's broker bars.
3. Write to **staging** segments with checksums.

The robot ships its recorded broker bars (deployment warm-up bars included), recorded account frames, spreads, calendar and deal costs every day, into the capped robot archive (5.4). The daily match backtest (8.3) reads them from there.

**A running life never sees new data.**
- A life is pinned to a data-snapshot id, and the practice years are fixed.
- New data joins only at a fresh start or a declared snapshot change.
- The August–November 2026 data stays apart until a fresh start, after the spread recheck.

**Spread-scale recheck (monthly, plus on request).**
- For each pair and each hour of day, compare the median Dukascopy spread with the median broker spread over the same minutes.
- Do the same for rollover-hour costs, against the broker's charged costs.
- Drift over 10% becomes a **yes/no decision** in the morning summary.
- Known items already waiting for a decision: the EURJPY spread scale is about 15% low; the rollover table under-charges USDJPY by about 23% and EURJPY by about 17%.
- Nothing changes without the owner's yes, because it is a cost-policy change.

**One-minute ranking caution.** Results for one-minute ideas carry a flag. The demo selection does not rank them on gaps under 0.2 pip a trade, or on fewer than 200 trades.

---

## Chapter 10. Restarts and kills

### 10.1 Search: storage that is safe to kill

| File | How it is written | After a kill |
|---|---|---|
| Life config | Frozen at first start; its hash is in the manifest | A restart with different settings is refused unless the owner makes an explicit, logged change |
| Result segments | Append-only blocks, one per epoch, each with a 128-bit checksum. Sealed segments are immutable | A torn tail block fails its checksum and is dropped. Its tests are in staging or are re-run |
| Epoch staging | Each completed test is appended, with a group fsync every 100 ms | Completed tests are kept; at most the 12 in-flight tests re-run |
| Exact index partitions | Sorted, checksummed files, rewritten whole at a fold (write a temporary file, fsync, rename). Each fold's result is a new partition generation, sealed at the checkpoint; later writes go to bounded local deltas (5.2) | Always a whole old or a whole new partition. Open runs are rebuilt from the journal tail |
| Snapshots A/B | Dirty pages of chooser and filter state, each page checksummed, with a generation number | The newer valid generation is used |
| Manifest | Write a temporary file, fsync, rename, fsync the directory | Always a whole old or a whole new manifest |
| Luck ledger | Append-only, hash-chained | The torn tail is dropped, then rebuilt from committed epochs |

**What is checked is exactly what is used.**
- Every block is read into a private buffer. Its checksum is verified **on that buffer**, and it is decoded from the same buffer.
- Price files are read once into a shared-memory region. The region is verified and then **sealed against writes** before the workers attach.
- Data therefore cannot change between the check and the use. Damage is refused and reported, never used quietly.
- A damaged row block is re-run from its pick records in the exact index, counted as re-runs.
- A damaged snapshot is rebuilt from rows, in about 30–80 s at 50 M.

### 10.2 Search restart round, timed from program start (prediction)

| Step | Time |
|---|---|
| Read and verify the manifest and config | < 0.1 s |
| Load and verify the snapshot (≈ 0.6 GB at full scale) | 0.3–1.0 s |
| Load and verify prices into sealed memory (0.42 GB qualification; 1.67 GB at scale, cold disk) | 0.3–3 s |
| Replay the journal tail (≤ 10 rounds × 1,000 rows) | 0.2 s |
| Recompute in-flight epoch picks (deterministic) and spawn 12 workers | 0.1 s |
| **Start-up total** | **≈ 1–4 s, so a restart round of about 15 + 4 = 19 s** |

- **Index partitions.** Partitions are opened on demand, not at start. The first lookups after a restart may read cold partitions. This is measured in step 1.3, and in step 2.13 with moved partitions.
- **Same picks.** Picks after a restart are identical to an unkilled twin's, because picks depend only on seed and committed results.
- **Long jobs.** Switch rebuilds, proof re-runs and grading record their progress and finish atomically by a manifest change. A kill only resumes them.

### 10.3 Robot

- **State:** an intent journal (fsync per intent) plus snapshots every 15 minutes.
- **Restart sequence:** load the snapshot → replay bars since the snapshot from broker history → reconcile with the broker by intent id → resume.
- **A kill at any step of sending** leaves the intent SENDING or UNKNOWN. Reconciliation then adopts the order or closes it out. It is never lost and never sent twice.

---

## Chapter 11. Predicted numbers for every target

### 11.1 Search

| Target | Must / Stretch | Predicted | Arithmetic |
|---|---|---|---|
| Seconds a round | < 120 / < 30 s | **15 s normal, 19 s restart** (central 7.5 s). A round containing a cold rule switch: ≈ 42 s (NVMe) / ≈ 92 s (SATA) | 71 core-s ÷ 12 = 5.9 s, plus 1.5 s overhead = 7.5 s. The planning figure doubles the bar cost. A restart adds 1–4 s (10.2). Both met for normal and restart rounds. A cold-switch round meets the must but misses the stretch, because no epoch is issued during the rebuild (6.4) |
| Overhead a round | ≤ 30 / ≤ 5 s | **≈ 1.5 s** | Picks 0.05 + 4 fsyncs 0.08 + checkpoint share 0.1 + tail idle ~1.0 (longest tests first, lag-2 pipeline) + monitor 0.2. Both met |
| Backtests per 24 h | 700k / 2.8 M | **≈ 5.7 M** (range 3.4–11.5 M) | 86,400 ÷ 15 × 1,000, less one planned restart (+4 s). Both met |
| Flat with depth | ±8% / ±5%, and 847→10k ideas | **Within 2%** | Each possible repeat needs at most one partition lookup. Each checkpoint folds at most 10,000 new keys and reads only the partitions they touch, each at most 1 MB (Chapter 4). The idea draw goes from 1 to 3 ms. Both met |
| Memory peak | < 6 / < 3 GB | **1.6 GB qualification; 3.13 GB full scale**, with restart, heavy case, scan and grader overlapping | Chapter 0.4: 1.21 + 0.42 and 1.46 + 1.67. Must met. Stretch met on the qualification workload. At full scale, 3.13 GB is just over the 3 GB line, so the stretch is not met there. If step 1.5a freezes a `parzen` configuration: + ≈ 0.15 GB at full scale (≈ 3.28 GB), plus its bounded estimator state for the active rule and the 3 warm rules, measured in 1.5a; must still met |
| Memory growth | ≤ 50 / < 10 MB per 1,000 rounds | **< 2 MB per 1,000 rounds** | All capacity is preallocated; the filter is never enlarged; arenas are freed per batch. Every chooser configuration must also pass the 10⁶→10⁷ memory line of 7.6 before it can be frozen |
| Disk a round | < 5 / < 1 MB | **1.02 MB** (band 0.66–1.23) | Chapter 0.5. Must met; stretch missed under option B, met under option A (0.92 MB) |
| Disk total | ≤ 200 / ≤ 60 GB at 50 M | **58 GB at 50 M; 150 GB at 150 M**; peaks +2 GB (+2 GB move staging while moving); nothing moved | Chapter 5.4 |
| Learning benchmark | 4/5 seeds: best ≥ 1.80 and ≥ 2 ideas ≥ 1.5; beat random on every seed / the same within 50k tests | **Must: 4–5 of 5 seeds; unique good results per test ≥ 3× matched random. Stretch: about 3 of 5 seeds at 50,000 tests, not promised** | For the provisional chooser (discounted Thompson sampling plus the card, 10% floor): 45% of tests are neighbour tests, at the observed 12× hit rate against non-neighbour tests. The chooser actually run is the head-to-head winner (7.6). If it is not the provisional one, this prediction is restated with the same arithmetic in step 1.5b, before any real seed. The stretch is read at the 50,000-test mark of the same runs. The better old chooser needed about 101,000 tests to reach 1.795–1.891. It is judged after the landscape gate |
| Share of good results | 2nd half > 1st half, every seed | **Higher by 30–100%** | Concentration in idea draws rises as counts accumulate |
| Keeps finding | Every 500-round block until 90% found / 95% | **Until ≥ 95%** | The 10% floor gives 50,000 random tests a block. Over 847 ideas that is about 59 tests per idea a block; over 10,000 ideas, about 5. New ideas get up to 50 introductory tests, never more than the legal grid size. Report peak discoveries separately. On input 4's fixed landscape, count each planted idea once, at its first qualifying discovery. Every 500-round block starting below 90% coverage must yield a new planted idea. Also report the 95% stretch |
| Repeats | 0 exact; near-copies < 5% / < 1% | **0 exact; < 1% near-copies** | The filter has no false negatives, and every positive is confirmed in the exact index. Behaviour sketches stop copies from becoming elites |
| Scoring switch | 50 M in < 10 min, 0 re-runs / within one round's budget | **Warm rule < 1 s after outstanding epochs finish. Cold rule ≈ 27 s (NVMe) / ≈ 77 s (SATA), with no new epoch issued meanwhile. 0 re-runs; 160 MB** | 41.1 GB ÷ 1.5 GB/s. Scoring 50 M rows × ~0.3 µs ÷ 11 cores ≈ 1.4 s. Chooser-state rebuild ≈ 5 s of CPU, overlapped with the read. Must met. Stretch met on NVMe (27 s, inside a 30 s round), missed on SATA |

### 11.2 Robot

| Target | Must / Stretch | Predicted | Arithmetic |
|---|---|---|---|
| Replay on the same prices | 100% / 100% | **100%** | Same code, recorded frames and recorded broker replies; deterministic |
| Real demo fills | ≥ 98% overall; ≥ 99% on time / ≥ 99.5% | **≈ 99.3% overall and on time if the 23 old price-model misses were feed gaps; ≈ 97.6% if they were intra-bar modelling (must at risk)** | Old: 32 misses in 1,352. If the 23 were feed gaps, judging on broker bars removes them: 9 ÷ 1,352 = 0.67%, so ≈ 99.3%. If they were intra-bar modelling, they remain: 32 ÷ 1,352 = 2.4%, so 97.6%, under the must. Step 2.6 classifies them first (Ch. 12). Late misses ≈ 0.005% of bars, so about 0.1 trades per 1,400. Stretch not promised |
| Late bars | < 0.1%, ≤ 1 per idea on slow timeframes / < 0.01%, 0 | **≤ 0.005% against the declared 2 s late line; 0 on slow timeframes** | 15 ms of work a minute at above-normal priority; the remaining risk is terminal stalls |
| Time and memory per idea | Flat 30 / 90 days | **Flat**: state bounded, journals rotate | No per-idea history is held |
| Ideas on 4 GB / 2 vCPU | 114 / 300 | **114 at about 2.4 GB; 300 at about 2.5 GB** | Windows 1.8 + terminal 0.5 + robot 0.05 + 0.5 MB × N. CPU at 300 ≈ 15 ms a minute. The 200 pending-order cap may need a second account above 200 |
| New part, in steps | 1 h; 1 h; < 1 week / 10 min; 10 min; < 24 h | **Searched in about 20–30 min; demo-ready in about 35–45 min; built-to-ready under 1 day** | Build for 2 targets plus all checks ≈ 15–25 min; worker roll 1–2 min; first tests within one epoch; robot takeover ≈ 5 min. The 10-minute stretch is not promised, and is argued with step-1 build timings |
| Logs a day | < 200 / < 50 MB | **≈ 3 MB raw, about 1 MB compressed at 114; < 10 MB at 300** | Bars 28 × 1,440 × 16 B = 0.65 MB; decision digests 114 × ~400 × 16 B = 0.73 MB; order and deal events about 0.5 MB; status text about 1 MB |
| Recovery | 15 / 2 min | **20 s drop: about 10 s; broker loss: about 30 s; frozen terminal: about 2 min; reboot: about 3 min** | Chapter 8.6. Must met; stretch met except for reboot |

### 11.3 Scale

| Target | Must / Stretch | Predicted |
|---|---|---|
| Rounds in one life | 20,000 / 60,000 | Met: 3.5 / 10.4 days at 15 s a round, with nothing growing |
| Stored results | 50 M / 150 M | Met: filter capacity 160 M (past it, positives are confirmed in the exact index); disk 58 / 150 GB |
| Ideas | 10,000 / 30,000 | Met: 65,536 slots; chooser 90 / 270 MB |
| Parts | 300 / 900 | Met: 65,536 ids; build time grows with parts and is measured |
| Pairs | 28 / all broker pairs | 28 met; each extra pair adds 60 MB of prices |

**Older owner lines** (under 300 s every round, restart under 900 s, deep under 1.5× shallow, under 5 minutes to 5,000 rounds): all met by the predictions above.

---

## Chapter 12. The biggest risks

| Risk | Effect | What we do |
|---|---|---|
| Real parts cost far more than 80 ns a bar, or the reference fill rules need M1 checks throughout | Round time rises | Step 1.1 measures first. The planning figure already doubles the cost, and the must allows 8×. Profile the top two parts and fix them with shared streaming helpers, never a second variant |
| Learning misses 1.80 on 2 seeds (the better old chooser hit 1.795 on one seed) | Benchmark fails | Chosen by 7.6 and frozen at step 1.5b after input 4's landscape, before any real seed |
| No chooser configuration passes the head-to-head | No chooser can be frozen; the learning must is at risk | Phase 1 stops at step 1.5a. The owner gets the tables and a yes/no decision. No real seed runs on an unproven chooser |
| The landscape winner does not carry over to real backtests | Real seeds disappoint | No post-freeze swapping on real seeds. If step 1.6 fails, Phase 1 stops and reports; changes need a new pre-registration and fresh seeds |
| `parzen` is young (README-level evidence, no published learning results), and its raw trial log grows | The challenger could grow or misbehave | It is run only in the windowed mode, on a pinned release. Pass lines 6–8 disqualify it if cost or memory grows. The card is our own code and stays the default |
| TS-UCB and discounted Thompson sampling exist as papers, not as checked crates | Our implementation could be wrong | Written from the papers on the same per-idea state as T. Determinism and the pass line judge them. A wrong implementation can only lose to T; nothing is frozen untested |
| Linux and Windows floating-point results differ | The two-machines test fails; robot replay drifts | Pure-Rust maths library, no fused multiply-add, one CPU baseline. The cross-machine check is part of every part's checks from step 1.1 |
| Input 3's formulas need data the monthly summary lacks | Switches need re-runs of every original | Fix the summary fields after input 3 arrives, before Phase 1 freezes |
| Disk type unknown | A spinning disk would make cold switches about 5 min. The search pauses during a cold switch, so that round would exceed 120 s | Measured in step 1.2. Warm rules cover the common switches. On a spinning disk, rules likely to be switched to are registered warm |
| Windows plus terminal use more than 2.3 GB | Fewer ideas fit | Measure in the capped virtual machine in step 2.6. Cap chart bars and symbols. The robot itself is small |
| The 23 old price-model misses were intra-bar modelling, not feed gaps | Real-fill match about 97.6%, under the 98% must | Classify the misses on a recorded day in step 2.6, before the soak. If they are intra-bar, propose one of two options to the owner: declared tolerances that cover intra-bar order, or a fill-rule change in the one simulated broker, which needs the owner's yes |
| Bridge reliability (named pipes, terminal stalls) | Late bars, stuck states | Early spike in step 2.6; watchdog; every state has a timeout |
| Broker caps (200 pending orders, unknown position cap) | Missed trades above about 200 ideas | Measure the position cap on demo; a second account is an owner decision |
| One-minute feeds differ (74% same trade) | Weak demo match for one-minute ideas | Judge on broker bars; apply the one-minute ranking caution; report per timeframe |
| Honesty inputs late (year split, pass marks) | The exam cannot freeze | Propose defaults at build start for the owner's yes (Appendix C) |

---

## Chapter 13. Build plan in small steps

Each step proves one number before the next starts. A failed step is fixed before moving on, or its target is argued down with evidence (stretch only).

### Phase 1: core proof

| Step | Build | Proves (one number) | Exam test |
|---|---|---|---|
| 1.1 | Minimal engine; the 847-world parts with their golden cases (shared engine); cost part; summary; random picks; in-memory results | **Cost of one backtest** (light, M1, heavy) and **flat round time**, measured on real qualification rounds at shallow depth, 5 repeats, compared with the Chapter 0.3 predictions | First step |
| 1.2 | Result store, summary rows, exact tested-setting index (the pick journal), score of record | **Disk a round before the free-count index** (predicted 0.996 MB), plus disk read speed and index lookup and fold time with cold partitions | (Flat numbers, disk) |
| 1.3 | Epoch commit, snapshots, manifest, restart | **Restart round time** (19 s, with index partitions cold), and identical picks after random kills | Kill at any moment |
| 1.4 | Measure at two depths early: rounds 100 and 1,100 on made-up scores, then real batches | **Early memory and time slope** (< 2 MB per 1,000 rounds; within 2%). The memory-growth target itself is read over at least 5,000 rounds in step 1.7 | Flat numbers (early) |
| 1.5a | Filter and near-copy sketches. The unused-setting rule with its free-count index. The 16 configurations: idea rules T, U, G and C, each with the card or windowed `parzen` (pinned release), each with a 10% or 0% floor. R, and the generated landscape, tuned on calibration seeds 101–105 (7.6). Commit the pre-registration hash to the ledger, then run the head-to-head (7.6). Measure disk per round again with the free-count index enabled (predicted 1.02 MB under option B) | **Head-to-head winner** meets the 7.6 pass line on 30 landscape seeds, with cost per pick flat from 10⁶ to 10⁷ tests (the 10⁴ reading reported), nearly exhausted grids included. If no configuration qualifies: stop and report | Learning (choice of chooser), Fair comparisons |
| 1.5b | Freeze the winner into the life config. Restate its learning predictions if it is not the provisional configuration. Input 4's fixed landscape | **Keeps finding:** peak discoveries reported separately. On input 4's fixed landscape, each planted idea is counted once, at its first qualifying discovery. Every 500-round block starting below 90% coverage must yield a new planted idea. The 95% stretch is also reported. Plus same-picks determinism, including a broken-version test | Learning (stall part), Speed change |
| 1.6 | Five real 847-idea exam seeds plus matched random for the frozen 1.5b chooser, under a dated comparison rule | **Learning benchmark** | Learning, Fair comparisons |
| 1.7 | Generated parts and ideas (300 parts, 10,000 ideas, 28 pairs). Preload 30 M results. Grow to 20,000 rounds on made-up scores. Run matched real batches at rounds 1,000 and 20,000, with restarts and the heavy case | **Round 20,000 within 8% of round 1,000**, plus memory peak, memory growth over rounds 1,000–20,000 (at least 5,000 rounds; must ≤ 50 MB per 1,000 rounds), and disk total | Scale, Flat numbers, Heavy case |
| 1.8 | 24 h of real backtests at full must-scale history; 2,000 real rounds | **Throughput** (700k must) | Throughput |
| Gate | One report with all four numbers, each workload named | Phase 1 passes | — |

### Phase 2: everything else (starts only after the Phase 1 gate)

| Step | Build | Proves |
|---|---|---|
| 2.1 | Warm and cold rule switching, observers, re-run counting | Switch time at 50 M; zero re-runs for summary rules; every original scored and each necessary replay counted |
| 2.2 | Grader, studies, ledger refusals, separate users | Uncounted-study refusal; no peeking |
| 2.3 | Full catalogue from the reference pack (76+ parts) | Golden pass count (catalogue-wide robot replay is verified at step 2.5) |
| 2.4 | Worker roll, catalogue generator | New-part search timings (robot takeover is timed at step 2.5) |
| 2.5 | Robot runtime offline, with a simulated bridge, and robot takeover. Check 6 (robot replay) is switched on and required before deployment | 100% replay. After building the host, verify catalogue-wide replay and time robot takeover before deployment |
| 2.6 | MQL5 bridge in a 4 GB, 2-vCPU capped virtual machine on demo; record a day | Recorded-day replay; sizing; zero spread; Windows memory; classification of price-model misses (feed gap against intra-bar); real entry and bar-close exit fill delay, which may tighten the 5 s match tolerance before sign-off (8.3) |
| 2.7 | Intent journal, reconciliation, stops, IDs | Kill at every send step; 1,000 deploys; 20 s drop |
| 2.8 | Priority and timing work | Late bars with one vCPU busy |
| 2.9 | Cap accounting; position-cap measurement | Cap behaviour |
| 2.10 | Daily top-up, spread recheck, calendar archive | Daily top-up running; drift report |
| 2.11 | Supervisor, watchdogs, morning summary, alerts; search limit handling (watermarks, overflow queues) | Detection times; search and robot Limits exam (lowered thresholds and injected exhaustion) |
| 2.12 | 5-day slope gate, then the 30-day soak | Flat time and memory; logs; match over ≥ 1,000 trades |
| 2.13 | Move-and-restore machinery | Return time; lookup and restart time with cold partitions |
| 2.14 | Paid server, after the soak passes; repeat the 5-day gate there | Same numbers on the real server |

---

## Chapter 14. How each exam test will be run

"Inputs" refers to the list in section 3. "P1" or "P2" is the phase in which the test is run.

### First step and one system

| Test | How it is run | Inputs | Why it passes |
|---|---|---|---|
| Cost of one backtest (P1) | Step 1.1: time light, M1 and heavy tests and full real qualification rounds, 5 repeats; compare with Ch. 0.3 | 1, 2 | Measured before anything else is built |
| One definition per part (P2) | A tool traces each registered part to its single file. A source scan shows no part name in the engine, search or robot code. Builds use the same source hash for both targets | 2 | Compile-time registry; the parts crate is the only home |
| Mutation (P2) | Edit one part. Backtest, search rows and robot replay all shift identically; the diff of outputs is compared | 1, 2 | All three link the same library |
| New part joins mid-life (P2) | At round N, add one file, with a qualifying case and a pre-fixed selection setting. The change list shows one file. Time: addition → first test → demo-ready. The first demo order is timed separately, in market hours | 1, 2, 6 | Worker roll, catalogue generator, robot takeover (2.5, 7.3) |
| Every part trades live (P2) | After every change, report two counts: parts trading live, and parts whose live replay equals the backtester. Each part runs on a case where it changes the outcome; trailing exits trail on demo | 2, 6 | No allow-list; the robot runs any composition |
| Same inputs live (P2) | Compare recorded live frames with the replay builder's frames, per part | 1, 6 | One input builder (Ch. 3) |
| Failing part (P2) | Add a part that breaks a golden case or the no-look-ahead check; show "refused" in search and deploy | 2 | Check gate (2.4) |

### Scoring choice

| Test | How it is run | Inputs | Why it passes |
|---|---|---|---|
| Choose the rule (P2) | The same 100k tests ranked under net profit, Sharpe, balance and R² | 3 | Rules are parts; the setting picks one |
| Add a custom rule once (P2) | Add equity R² as one file; the change list shows one file | 3 | Registry |
| Switch at depth (P2) | See the steps below this table | 3 | 6.2, 6.4 |
| Switch is counted (P2) | Ledger look count before and after. With the test count held fixed, each additional switch, a return to an earlier rule included, advances the luck line | 5 | 6.5 |
| Honesty holds (P2) | Later-year check and luck line on two rules, each with its own pass mark | 5 | The grader is independent of the rule |

**How "Switch at depth" is run:**
1. At 50 M rows, switch between a warm rule and a cold summary rule. Count backtests run during the switch: 0. Show that no epoch is issued between the freeze and the commit.
2. A separately written reference scorer recomputes all scores from the same rows and does a plain full sort. It lives in the owner-side exam tools, is not the scoring part, and is never used for decisions.
3. Rankings must match within the stated fixed-point precision. Next picks must equal those the chooser makes from the reference ranking.
4. Spot values are checked against input 3's worked formulas.
5. Then switch to daily R² on a 1 M-result copy of the life, because originals without sufficient retained observations are replayed. Show that:
   - every original is scored, and each score is attached to its original serial;
   - each necessary replay is counted apart from chooser repeats;
   - once every original has a score, all rule-dependent chooser state is rebuilt through the frozen serial from the new scores and stored sketches in serial order, and ranking and state are committed together before any pick is issued.

### Matching and honesty

| Test | How it is run | Inputs | Why it passes |
|---|---|---|---|
| Trusted results reproduced (P1 for the 847-world parts on the shared engine, P2 for all) | Run every golden case | 1, 2 | Gate in 2.4 |
| Two machines (P2) | A 20-round mini life and a recorded-day replay on Linux and on the Windows virtual machine; compare row hashes and pick streams | 1, 2 | Bit-identical maths (Ch. 1) |
| Speed change (P1) | Continue a saved life on the old build and on the new build for N epochs; compare picks and rows bit for bit. A deliberately broken build (summation order changed) must fail | — | Deterministic picks; continuity test |
| Damage caught (P1) | Flip bytes in a row block, a snapshot page, an index partition and a price file. Change a file between check and use. Show refusal each time | — | Verify the buffer you use; sealed memory |
| Uncounted study (P2) | Leave a study output without a ledger entry; grading refuses | 5 | 7.4 |
| No peeking (P2) | Plant a later-year result; the pick stream hash is unchanged | 5 | Separate user; no code path reads it |
| Real test runs (P1/P2) | Tests run on the target's pinned toolchain; the runner fails on any skipped test. Rebuild the engine and rerun; golden cases are data files | 2 | — |
| Fair comparisons (P1) | The head-to-head pre-registration (7.6) and a dated, hashed comparison rule for the real seeds are both in the ledger before their runs start | 4 | — |

### Long life

| Test | How it is run | Inputs | Why it passes |
|---|---|---|---|
| Harmless code edit (P1) | Continue one life across two builds. A snapshot schema hash is checked; a build that changes it must bring a migration plus a continuation test | — | Explicit, versioned formats |
| Kill at any moment (P1) | Random kills of any or all processes: mid-epoch, mid-checkpoint, mid-fold, mid-scan; cut connections. Restart round < 120 s (predicted 19 s); picks equal to an unkilled twin | 1, 2 | Ch. 10 |
| Limits (P2) | After the four-number gate (step 2.11): list every limit (5.6), lower the thresholds and inject exhaustion, for the search and the robot. Only a specific limit check that blocks a named Phase 1 test is brought forward | — | Every limit warns, then degrades safely |
| Same settings (P1) | Config hash before and after a restart | — | Frozen config |
| Safe cleanup (P1) | Cleanup during a live run. It deletes only files in the temporary area that are older than their lease and not named in the current manifest | — | Deletion is impossible for referenced files |
| Heavy case (P1) | The 2.46 M-trade test during a full round; report the peak | 2 | Streaming summary; predicted 16 MB extra |
| Throughput (P1) | Step 1.8, 24 h | 1, 2 | Predicted 5.7 M |
| Move and restore (P2) | Move verified sealed index partition generations (recently accessed ones included), result segments, score columns and ledger segments off. Stream them back through the 2 GB staging budget, verify and time them. Measure repeat-check lookup time and restart time with cold partitions | — | 5.5 |
| Scale (P1) | Step 1.7 | 1, 2, 4 | Ch. 0, 5 |
| Flat numbers (P1) | Steps 1.4 and 1.7–1.8; one report with all four numbers | 1, 2, 4 | Ch. 4 |
| Learning (P1) | Steps 1.5a–1.6: the head-to-head tables and per-block picture for each configuration; then tables per seed, second-half share, repeat caps, landscape blocks, the picture, and random kills during seeds showing no dip | 4 | Ch. 7 |

### Robot (all P2)

| Test | How it is run | Inputs | Why it passes |
|---|---|---|---|
| Recorded-day replay | Record a demo day, including a busy close and a restart with intents outstanding; replay through the real robot loop | 6 | Deterministic runtime and recorded replies |
| Zero spread | Zero-spread cases for both feeds | 2 | Feed-typed cost part |
| Rollover | The recorded rollover case, plus live rollovers in the soak: shown as a labelled difference, with swap in the record | 2, 6 | Broker cost recorded beside the model |
| Late bars and downtime | Pause the robot for 10 minutes, then resume: no entry is sent; exits are sent and labelled | 6 | 8.5 |
| Broker refusal | Simulated refusal, silence and a late fill | — | 8.4 |
| Stop protection | Fixed cases: a retry against a tighter broker stop; a position with no stop | — | 8.4 |
| No lost or double orders | Kill at every step of sending | — | Write-ahead intent journal |
| Trade IDs | 1,000 simulated deploys | — | 64-bit counters |
| Terminal drop | Cut the pipe for 20 s | 6 | Reconciliation; timeouts |
| Sizing | Compare sizes on a recorded day at equal balance | 6 | One sizing part |
| Order caps | Many ideas signal at once | 6 | Cap accounting |
| Lateness under load | Capped virtual machine with one vCPU busy, 7 days | 6 | Predicted ≤ 0.005% |
| Real fill match | Daily per-timeframe tables, ≥ 1,000 trades, pre-signed tolerances (8.3) | 6 | 8.3 |
| 30-day soak | 114 ideas, 4 GB, 2 vCPU; the 5-day slope gate first; injected reboot, terminal freeze and broker drop | 6 | Ch. 8, 11.2 |

---

## Chapter 15. Running unattended

### 15.1 Detection

| Problem | Detected by | Within |
|---|---|---|
| Dead search process | systemd plus a heartbeat file every 5 s | 10 s |
| Stalled search (no completed test) | Watchdog | 60 s |
| Low disk (either server) | Watermark checks | 10 min |
| Low memory | Free-memory and memory-pressure checks | 30 s |
| Leftover job | Every job holds a lease renewed every 30 s. An expired lease means the job is killed and its temporary files are freed | 2 min |
| Dead or stalled robot | Watchdog service, bridge heartbeat | 30 s |
| Stale news calendar, or clock error | Robot checks | 5 / 10 min |

### 15.2 Fixes that happen by themselves

- Restart any dead or stalled process (safe by design).
- Pause background jobs under memory pressure.
- Move sealed items to verified secondary storage from the 170 GB move line (5.5). Nothing local is released until a verified copy exists.
- Pause new tests at the disk watermark.
- Compress and ship old robot journals.
- Restart the terminal.
- Reconcile orders.
- Skip entries while inputs are stale.

### 15.3 Never automatic

- Deleting anything a manifest names, or any state in use.
- Changing trading settings: demo selection, sizing, account.
- Cost policy (spread scale, rollover table).
- Honesty settings.
- Rule switches.
- Fresh starts or resets.
- Paid-server actions.

Each of these is a yes/no line in the morning summary.

### 15.4 Morning summary (07:00 owner time, plain words, under 500 words)

1. **Solved or not**, on the first line.
2. **The four core numbers:**
   - last-24 h median round time (normal and restart);
   - memory peak and slope;
   - disk per round and total;
   - learning (best, ideas at or above the good line, share of good results this half against last).
3. **Robot:** match rate (overall and on time), late bars, ideas live, any stuck item (should be none).
4. **What fixed itself overnight**, one line each.
5. **Yes/no decisions waiting.**
6. **"Made-up test scores"**, stated first in any practice-run report.

### 15.5 Alerts

- An alert is sent only when a decision is needed, or when a failure persists 15 minutes after automatic fixes.
- The channel is email by default, or another channel the owner chooses.

---

## Appendix A. Fixed rules, and where the design keeps them

| Rule | Kept in |
|---|---|
| 1 One system | Ch. 2–3: one parts library, one input builder, one cost part with feed type; no GPU |
| 2 Forex only | Throughout |
| 3 ICMarkets costs | Ch. 3 (input 9); cost policy changes need the owner's yes |
| 4 Each pair on its own | 7.1: no shared state across ideas or pairs |
| 5 Scoring choice | Ch. 6 |
| 6 Honesty | 6.5, 7.4 |
| 7 Never lose learning | Preface; snapshots and rows survive code edits (Ch. 10) |
| 8 Never make it worse | Continuity same-picks test, with a broken-version check (Ch. 14) |
| 9 "Exactly" | Replay 100%; real fills measured against signed tolerances |
| 10 Sizing and timeframes | Shared sizing part; one-minute ideas trade live |
| 11 Trade IDs | 8.4 |
| 12 Kill at any moment | Ch. 10 |
| 13 Never delete what is needed | 5.5, 15.3 |
| 14 Small server | Capped virtual machine first; paid server last (2.14) |
| 15 Reviews do not gate demo | Demo selection is automatic; real money is out of scope |
| 16 Big things only | Appendix B |
| 17 Reports | 15.4 |
| 18 Two phases | Ch. 0 and Ch. 13 |

## Appendix B. Parked list (one line each)

- Hand-slip and hostile-user protections on owner commands.
- A second broker account above 200 ideas (owner decision when needed).
- A GPU path (not needed).
- Moving data off the machine in production (only needed above about 150 M results).
- Daily-resolution summary fields (only if input 3 or a chosen rule needs them).
- Hierarchical Thompson sampling over ideas (needs one chosen hierarchy; ideas share several parts).
- A CMA-ES refiner for ordered numeric settings of top ideas (no categorical or changing spaces; population doubles per restart, so it must be capped).
- Sequential Halving as a periodic idea-pruning step (fixed-budget best-arm method).
- A short-window pre-test for Hyperband-style budgeting (no evidence that a short window predicts the full result).
- BOHB, which is Bayesian optimisation plus Hyperband (bandits 29, partly supported). It is parked until a cheap fidelity is validated (bandits 27, supported). Its per-pick growth is unsourced (optimisers 43; bandits 31).

## Appendix C. Owner decisions needed before the exam freezes

1. Year split, confirmation statistic, pass marks and luck adjustment (input 5). The proposed luck default is in 6.5.
2. Proof-keeping option (default B, 5.3).
3. Near-copy definition (7.2) and match tolerances (8.3), signed before the runs.
4. Warm rule set (default: the default Sharpe rule, net profit, monthly R², the old score rule).
5. Confirm the search server's RAM and disk type, and that the archives include the GBP conversion pairs.
