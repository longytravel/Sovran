```markdown
**Not ready:** two gaps must be fixed on paper first — the test that picks the chooser could fail every candidate for the wrong reasons, and one piece of bookkeeping has no memory or disk budget.

Both need only edits to the plan. Nothing is built or measured yet.

## The design in five sentences

1. Everything is written in one language, Rust, plus a small MetaTrader script (MQL5) that only carries messages to and from the robot.
2. Each trading building block is written once, and the same compiled copy runs the backtester, the search and the demo robot.
3. Speed stays flat because every round does a fixed amount of work and never re-reads history.
4. Memory stays flat because everything gets its full size at the start, and disk stays small because each test keeps a one-kilobyte summary.
5. Learning keeps a small fixed record per idea, never repeats a test, and makes the same picks after a kill or restart.

## The chooser, version 2

It picks which idea to test, then which settings (mostly near that idea's best results, one test in ten random); the open choice among 16 variants is decided by a head-to-head fixed in advance, on made-up test scores, at build step 1.5a, before any real run.

## The four numbers

| Number | Must | Stretch | Predicted |
|---|---|---|---|
| Time per round | under 120 s | under 30 s | 15 s; 19 s after a restart (predicted) |
| Peak memory | under 6 GB | under 3 GB | 3.07 GB at full size; 1.6 GB on the first workload (predicted) |
| Disk | under 5 MB a round; 200 GB total | under 1 MB; 60 GB | 0.996 MB a round; 57 GB at 50 million results (predicted) |
| Learning | 4 of 5 runs hit the target and beat random picking | the same within 50,000 tests | 4–5 of 5 runs; stretch about 3 of 5, not promised (predicted) |

With the budget fix, disk would likely be about 1.02 MB a round (reviewer's estimate), missing its stretch.

## Three biggest risks

1. **Learning has no margin.** A reviewer found the prediction overstated: start-up tests take about 42% of the benchmark run, and the best old chooser hit the target on one run of two.
2. **The chooser test may pick badly or not at all.** If no variant passes, building stops at step 1.5a, and two written versions of its deciding rule disagree.
3. **Demo match.** Predicted 99.3%, but 97.6% (under the 98% must) if old misses came from price moves inside a bar.

## First three build steps, after the fixes

1. Build the smallest engine and measure one backtest and one round against the predictions; every speed figure rests on this.
2. Build the result store and measure disk per round.
3. Build save-and-restart; measure restart time and confirm identical picks after random kills.

## Reviewer verdicts

- Design review: Astra HAPPY, Neon HAPPY.
- Research round: Astra NOT HAPPY, Neon NOT HAPPY.
- Fable: NOT HAPPY, for the two gaps above.

**Total API spend so far: $21.50.**
```

Three things to know about this draft:

- **Verdict:** I wrote "Not ready" because Fable's two blockers are open and three of the five verdicts are NOT HAPPY.
- **Research round:** I only had Astra's and Neon's verdicts, not their reasons, so the file lists them without explanation.
- **Disk figure:** the 1.02 MB a round is Fable's own estimate, not the design team's.

(Total API spend on the design: $22.28)


**Final fix round (after the research round):** the last reviewer text was applied to the design and the decision table. Verdicts: ASTRA HAPPY (after one last disk-figure fix, review/ASTRA-final2.md), NEON HAPPY, FABLE HAPPY. Total API spend on the design: $24.42.
