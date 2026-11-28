**Verdict: NOT HAPPY.** There is one blocker, in how the real-fill match is judged (8.3 and Chapter 3, input 10). Two replacements fix it, and everything else is parked.

## Does it hang together, and will it deliver?

Yes, it is one system: one parts crate, one runtime, one input builder and one cost part, linked into three hosts. All 15 section 8 items are present. The scoring choice and Phase 1 first both hold.

- **Speed and storage:** the musts are met with wide margins (15 s against 120 s; about 1 MB against 5 MB).
- **Memory:** the must is met, but with less room than the design claims (risk 2).
- **Learning:** this is the weak leg. Its prediction is asserted, not derived, so steps 1.5–1.6 are the real test.

One loose end: ASTRA c4's two wording fixes were never merged. Sections 0.1 and 11.1 still say only repeat checks read history, while 5.5 lets checkpoint folds read too.

## Is the Phase 1 arithmetic believable?

For every must, yes. The sums re-add (71 ms, 5.9 s, 0.88 GB, 57 GB). The 80 ns a bar is a guess for a whole pipeline, but the must sits 16× above the central figure.

**Most likely missed: the 3.07 GB full-scale memory peak.** Section 5.1 says measured memory includes kernel dirty pages, but the 0.4 table counts none.

- **Checkpoint:** up to 0.31 GB dirty.
- **Index fold at 50 M:** about 0.45 GB rewritten (FABLE's parked estimate).
- **Total:** about 3.8 GB.
- **Prices:** 20 B a bar must also cover the derived timeframes, which add about 29% more bars. That is tight.

The 6 GB must still holds. FABLE's pick, disk at 0.996 MB a round, is just as sure to miss and I agree with it; it is harmless to the must.

## Three biggest risks the others missed

1. **The match judge is not the robot's twin.** This is the blocker below.

2. **Ideas, not depth, are the uncontrolled size.**
   - Section 5.6 allows 65,536 ideas. Each costs 9 + 3 × 6 = 27 KB, so 1.77 GB against the 0.27 GB budgeted.
   - The peak then becomes 3.07 + 1.50 + 0.76 of dirty pages = about 5.3 GB, against the 6 GB must.
   - Section 7.3 adds each new exit or filter to existing entries' templates. If each template is a new idea, 100 entries × 28 pairs × 5 timeframes is 14,000 ideas per new exit.
   - Five such exits fill the slots, and new parts then queue instead of joining.
   - Fix: say how a new exit grows the idea count. Cap ideas at 30,000 (peak about 4.4 GB) until step 1.7 measures. Add dirty pages to 0.4.

3. **The learning gate may be mis-calibrated.**
   - The 1.80 line comes from input 4's runs on their own practice window. Assumption A1 guesses 2010–2017 and treats another window as only "+12% time". The top-20 were scored on 2010–2018, and a different window moves every score.
   - Section 7.1 caps one idea at 5% of an epoch. That is 12 tests × 404 epochs = 4,848 tests at most in the benchmark.
   - The brief says 73 of 95 good results in one deep stretch came from ideas past 5,000 tests. That is suggestive, not proof.
   - Fix: the dated rule names the window input 4 used. Step 1.5 sets the cap before any exam seed runs.

## Blocker: the real-fill must cannot be met as 8.3 is written

The must is at least 98% matched, with zero robot-decision misses.

- **Sizing.**
  - Section 8.3 requires "equal rounded volume". Chapter 3 gives the backtest a simulated account for input 10, while the robot reads the broker account shared by 114 ideas.
  - The volume step is 0.01 lot, so a 0.50-lot trade is 50 steps. A balance gap of only 0.2% changes the rounded volume on about 0.2% × 50 = 10% of trades.
  - That puts the match near 90%. The real gap will be larger, because one balance carries 114 ideas' profit and the other carries one.
- **Continuity.** A backtest run "each day" on that day's bars holds no overnight trade and re-warms its indicators. Every exit of a trade carried overnight is then unmatched. That is common on H1 and H4.

**In 8.3, replace** "Each day, the search server backtests every deployed idea on those bars and compares trades under the declared tolerances." **with:**

> "Each day, the search server extends one continuous backtest per deployed idea on those bars and compares trades under the declared tolerances. That backtest starts from the same warm-up bars the robot used at deployment and is never restarted, so part state and open trades carry across days. Its input 10 (balance and equity in GBP) is read from the robot's recorded account frames, not from a simulated account."

**In Chapter 3, input 10, replace** "Same field. The sizing test compares sizes at equal balance" **with:**

> "Same field. Replay and the daily match backtest (8.3) read the robot's recorded account values, so sizes are compared at equal balance."

## Parked (one line each, not blocking)

- **ASTRA c4:** apply its two wording fixes to 0.1 and the "Flat with depth" row.
- **FABLE:** its three risks and its parked list stand, the all-M1 round and the index-fold budget especially.
- **Luck ledger:** it "records every test" but has no bytes in the 0.5 disk budget.
- **News calendar:** Chapter 3 does not say where the practice-year history comes from.
- **Proof re-runs:** they count as tests in 6.5 and so raise the luck line; say whether that is intended.
- **Review effort:** seven rounds went mostly on rule switching and cold partitions, which are Phase 2. The first build review should retest Chapter 0.