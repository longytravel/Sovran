**Verdict: NOT HAPPY.** Two blockers, both in the chooser test, both fixed by the text edits at the end. Nothing else blocks.

## Does it hang together?

Yes. Every piece of work has a fixed size, parts are written once, and picks are a pure function of seed and committed results. Speed, memory and disk have real margin: 8× on the 120 s must, about 2× on 6 GB, 5× on 5 MB a round. The fixed rules hold.

Learning is the one core number with no margin. Settling it by a pre-registered test is right, but the test as written cannot do that job yet.

## Phase 1 arithmetic

Chapter 0 adds up. I rechecked 71 ms, 5.9 s, 0.88 GB, 1.67 GB, 996 B and 41.1 GB. All of it rests on 80 ns a bar, which step 1.1 measures first.

**Most likely missed: the learning benchmark.**
- **Introductory tests are ignored.** In the 847-idea world they take 847 × 50 = 42,350 tests, 42% of the run. Neighbour moves are then (101,000 − 42,350) × 0.45 ≈ 26,400, or 26%, not the stated 45%. At 50,000 tests they are about 3,400, or 7%, so the stretch prediction has no support.
- **The bar is above the reference.** The better old chooser scored 1.891 and 1.795, so one seed of two was under 1.80. A chooser that passes a seed half the time passes 4 of 5 only 19% of the time.
- **The head-to-head never tests this regime.** Its first reading is at 500,000 tests, five times the whole benchmark, and that whole block is introductory tests (10,000 × 50). Every configuration shares the intro size, so nothing tests it.

Suggested addition to 7.6 (not a blocker): "Benchmark-shaped arm: 847 ideas, 101 rounds, landscape seeds 1–30, every configuration, with introductory reservations of 10 and 50. The frozen configuration must beat R on unique good results per test at 50,000 and 101,000 tests on at least 24 of 30 seeds." It costs about 35 minutes of server time.

## Three risks the other reviewers missed

1. **The decision rule can pick on timing noise.**
   - Step 2 retains every passer "indistinguishable" from the leader at n = 30, and step 3 freezes the cheapest. Card configurations all cost about 15 µs, so greedy with no floor tends to win whenever the test lacks power.
   - One microsecond a pick is 1 ms on a 15 s round, far under rule 16's 5%.
   - CHOOSER-DECISION.md states a different rule: the provisional choice stays unless beaten by 5% at p < 0.05. Only one rule can be hashed.
   - Suggested step 3: "Cost decides only where median deep p99 differs by more than 50 µs a pick. Otherwise the order T, U, G, C, then card, then 10% decides." Update the decision table to match.

2. **The idea layer is rewarded for copies.**
   - Reward is 1 for any good result, near-copies included.
   - If counts and step sizes are drawn evenly, about 37.5% of neighbour moves stay inside the elite's ±1 box (0.5 × 0.5 + 0.5 × 0.25). There the landscape guarantees 95% trade overlap.
   - The "under 1%" near-copy prediction has no arithmetic.
   - Suggested: reward 1 only for a unique good result.

3. **Cost is timed under contention.** The cost-run arithmetic divides by 12, so twelve runs share cores and disk while p99 is measured. Suggested: time cost runs one at a time.

## Blockers

**Blocker 1: the gate can fail every configuration for reasons unrelated to quality.** With no frozen chooser there is no step 1.6, so the learning must cannot be met.
- **Line 6** baselines at 10⁴ tests. Introductory tests run to 500,000, so at 10⁴ no elite, density or `parzen` proposal has happened. The 1.2× ratio compares two different code paths, and `parzen` is near-certain to fail it.
- **Line 5** requires a near-copy share "no higher than R's". Random picking rarely lands beside an elite. A chooser that tests near good results, as the brief asks, will almost certainly exceed it.
- **Line 1** needs 1.5 × R's median. If R finds over 66.7% of planted answers, that is impossible, and nothing sets R's level.

Replacement text:
- Line 5: "Exact repeats 0. Near-copy share of good results under 5%. R's share is reported, not gated."
- Line 6: "Cost per pick at 10⁷ at most 1.2 × its value at 10⁶, for both the median and the 99th percentile. Median under 0.1 ms. The 10⁴ reading is reported, not gated."
- Add to "The landscape": "Before the pre-registration hash, the generator is tuned on calibration seeds 101–105, never reused, until R's median final planted share is between 15% and 40%."

**Blocker 2: the free-count index has no budget (section 8, items 5 and 11).** It runs in every configuration and can be updated on every pick. It is absent from 0.4's totals, 0.5's table and Chapter 4's 15 ms. Five bytes a test breaks "0.996 MB, stretch met".

Replacement text (the figures are my estimates; the team may substitute its own, but figures must exist before step 1.2):
- 0.4, "Free-count index cache": "The free-count index keeps a fixed 64 MB page cache, allocated at life start (**predicted**). Normal private memory is 0.94 GB; the full-scale peak is 3.13 GB."
- 0.5, new row: "Free-count index: ~24 B a test (**predicted**, band 8–80)." New total: "~1.02 KB, so 1.02 MB a round. Must met. Stretch missed under option B, met under option A (0.92 MB). 50 M results: about 58 GB."
- 7.6 predictions: "Free-count updates add under 5 µs to the median pick with a warm cache (**predicted**)."