Ready to build: all three reviewers are happy and no "must" target has been shown out of reach, though every number below is a prediction until the first build step measures it.

## The design in five sentences

Everything is written in one language, Rust, plus one small MetaTrader script that only passes messages and makes no trading decisions. Each part is written once, and that same copy runs in the backtester, the search and the robot, so anything backtested can trade live. Speed stays flat because a round only runs its 1,000 backtests and never re-reads or replays old results. Memory stays flat because all of it is set aside at the start, and disk stays small because each backtest keeps only a summary of under 1 KB, with trade lists rebuilt on demand. Learning sends nearly half of all tests to the neighbours of the best results so far, never repeats a test, and keeps one test in ten random so new ideas keep turning up.

## The four numbers

| Number | Must | Stretch | Predicted |
|---|---|---|---|
| Seconds a round | Under 120 | Under 30 | 15 normal, 19 after a restart (predicted). |
| Memory | Under 6 GB; growth at most 50 MB per 1,000 rounds | Under 3 GB; no growth | 3.1 GB peak at full scale, 3.8 GB by a reviewer's count; growth under 2 MB per 1,000 rounds (predicted). Must met, stretch just missed. |
| Disk | Under 5 MB a round; never over 200 GB | Under 1 MB a round | 1.0 MB a round, 57 GB at 50 million results (predicted). A reviewer expects nearer 1.4 MB and 78 GB. Must met, stretch doubtful. |
| Learning | 4 of 5 test runs reach best ≥ 1.80 with 2 ideas ≥ 1.5, and beat random picking | The same within 50,000 tests | Must met on 4–5 of 5 runs (predicted). Stretch not promised. |

## Three biggest risks

1. **Learning has no margin.** The better old chooser cleared 1.80 on only one run of two. Even a chooser that clears it 8 times in 10 fails the five-run exam about one time in four.
2. **Speed uses up room fast.** At the predicted speed, today's 847 ideas are used up in under a day and 50 million results arrive in about 9 days. Data starts leaving the main machine in about a month. The reviewer's fix is that you choose a remedy before the long run starts.
3. **Robot match on real demo fills.** It is predicted at 99.3%. It falls to 97.6%, under the 98% must, if the old misses came from how prices move inside a bar. A recorded demo day settles this before the 30-day run.

## First three build steps

1. Measure the real cost of one backtest (light, one-minute, heavy) and of a full round. Nothing else is built first.
2. Build the result store and prove disk per round.
3. Build restart, and prove a restart round takes about 19 seconds with the same picks after random kills.

## Reviewers and spend

- **Astra:** Happy (was Not happy before the last round).
- **Neon:** Happy.
- **Fable:** Happy, no blockers. Its findings are parked against the build steps, and two small agreed wording fixes are still to be applied.

Total API spend: $13.94.

(Total API spend: $14.52)
