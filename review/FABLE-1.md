**Verdict: NOT HAPPY** — one blocker, in the real-fill tolerances. Everything else is parked.

## Does it hang together?

Yes. It is one system: one parts crate, one runtime, one input builder and one cost part, linked into three hosts. All 15 section 8 items are present, the fixed rules hold, and Phase 1 comes first.

- **Speed, memory, storage:** the musts have wide margins (15 s against 120 s; 3.07 GB against 6 GB; about 1 MB against 5 MB) because nothing is sized by depth.
- **Learning:** this is the weak leg. The chooser is sensible, but its prediction is asserted, not derived, and stays unproven until step 1.6.

## Is the Phase 1 arithmetic believable?

The sums re-add: 71 ms mean, 5.9 s, 0.88 GB, 1.67 GB of prices, 996 B, 57 GB. It is believable for every must.

One caveat on speed: the round time uses a fixed 20% mix, but in a real life the chooser sets the mix. An all-M1 round is 240 core-s ÷ 12 = 20 s central and about 40 s at the planning figure. The must holds; the 30 s stretch does not.

**Most likely missed: disk at 0.996 MB a round (stretch under 1 MB), with 57 GB at 50 M next.**
- The margin is 0.4%.
- Section 6.2's own parts sum to 700 + 70 + 64 + 8 = 842 B, not 822 B. That gives 1.016 MB a round.
- The 0.7 KB assumes 2× compression of noisy fixed-point returns, and the sketch and hash will not compress.
- Good-result trade lists are budgeted at 5 KB, but an M1 idea's roughly 15,000 trades cannot fit in that.

The must survives a row three times larger. Tell the owner now that the stretch is "about 1 MB, not promised".

## Three biggest risks the others missed

1. **The learning budget does not match its own claim.**
   - 50 introductory tests × 847 ideas = 42,350 tests. That is 42% of the 101,000-test benchmark and 85% of the 50,000-test stretch.
   - After the 10% floor, neighbour moves are about 24% of benchmark tests, not "about 45%".
   - The only chooser known to come close scored 1.795 on one of two seeds, and the must needs 1.80 on four of five.
   - Fix: step 1.5 sets the introductory count under the dated rule (10 is a starting point), before any exam seed runs.

2. **The neighbour engine fights the near-copy must.**
   - By the design's own figures, neighbours yield 0.45 × 28.9% = 13.0% good, against 0.55 × 2.34% = 1.3% elsewhere. So about 90% of good results come from one- or two-step moves.
   - The sketch covers entry bar and direction only. A move in an exit or management setting mostly keeps the same entries, so overlap stays near 1.0.
   - Staying under 5% needs fewer than about 1 in 18 good neighbours flagged. "Under 1%" has no arithmetic behind it.
   - Fix: add the exit bar to the sketch, and measure the rate on two real seeds before the definition is signed.

3. **The Phase 1 scale proof lacks its raw material.**
   - Input 1 supplies 7 pairs. Step 1.7 needs prices for 28, and top-up is Phase 2.
   - The 847-idea world "runs out after a few thousand rounds". Step 1.8 wants 2,000 real rounds plus 24 hours at a predicted 5.7 M a day, about 7.7 M real tests with zero repeats.
   - The design never says what a pick slot does when an idea has no untested setting left, or which real tests fill the 24 hours.
   - Fix: name both before step 1.7. Bring forward a one-off download for the 21 extra pairs. State that an exhausted idea leaves the draw. State that the 24-hour run uses real backtests of generated ideas once the 847-idea world is spent.

## Blocker: the real-fill must cannot be met under the tolerance proposed in 8.3

The tolerance requires entry and exit "within one second of their expected times". This came in with ASTRA r1 item 6. Out-of-tolerance trades count as misses, so the 98% must is unreachable:

- **Entries.** Section 8.5 allows an entry when the bar is read up to 2 s after close. Add the 250 ms poll, the send and the broker. A legitimate on-time entry therefore fills more than 1 s after the bar open.
- **Stop and target exits.** The backtester checks stops on M1 bars, so the expected time is known only to the minute. The broker fills on a tick anywhere inside that minute. A ±1 s window covers about 2 s in 60, so roughly 97% of these exits would be scored as misses.

**In 8.3, replace** "Require equal rounded volume, entry and exit within one second of their expected times, and both fill prices within 0.5 pip." **with:**

> "Require equal rounded volume and both fill prices within 0.5 pip. Entries and bar-close exits must fill within 5 s of the bar open the backtest fills at; step 2.6 measures the real delay and may tighten this before sign-off. Stop and target exits must fall in the same M1 bar as the backtest's exit, or the bar on either side."

## Parked (one line each, not blocking)

- **ASTRA c4:** its two wording fixes (0.1 and the "Flat with depth" row) were never merged; apply them.
- **Late line (8.5):** declare 2 s as the late line in every table. Otherwise an entry skipped between 2 s and 15 s is an on-time miss caused by a robot rule, and that must is zero.
- **Bar close:** close bars on the server clock, not on the next tick. Quiet crosses can go more than 2 s without a tick.
- **Index fold:** it is outside the 1.5 s overhead. At 50 M, about 3,000 touched partitions × about 150 KB is about 450 MB rewritten per checkpoint, each with its own fsync and rename. Budget it in step 1.2.
- **Cold-switch scoring:** 0.3 µs a row for 672 values is optimistic. The 10-minute must is unaffected; the NVMe stretch is doubtful.
- **Fixed-point "exact" Sharpe:** state the precision. Small daily returns squared fall below the 1e-9 unit.
- **Volume input:** the scale differs between feeds, so refuse parts with absolute volume thresholds at the input check.