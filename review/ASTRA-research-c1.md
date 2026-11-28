Verdict: NOT HAPPY

1. Winner rule — **No.** §7.6 tests all 16 combinations. Tied learning leaders remain ambiguous, and the 10% cost band can select a slower winner. Replace steps 2–3 with “Choose the highest-median passer as leader, breaking median ties by the precommitted order. Retain the leader and any passer within 5% of it or indistinguishable from it by the specified paired test. Freeze the retained configuration with the lowest median deep p99 across cost seeds 1–3. Break exact cost ties by T, U, G, C, then card before parzen, then 10% before 0%.”
2. Stall target — **Yes.** Step 1.5b counts each planted idea once.
3. Unused settings — **No.** §7.6 bounds proposals but times CPU work alone. Replace “chooser CPU per test” with “elapsed chooser time per issued pick, including index updates and cold I/O waits.”
4. Evidence claims — **Yes.** §7.7 qualifies the exclusions and identifies rank weighting as a heuristic.
5. Rule switches — **Yes.** §7.1 preserves per-rule elites and verifies replay before activation.
6. Allocation — **No.** Shortening an epoch cannot satisfy a 5% share cap with one eligible idea. Specify “Cap each idea at 12 picks per nominal 250-slot epoch. Carry the round across additional epochs until 1,000 picks are issued or all grids are exhausted.”

In §0.6 use “Apply §7.6 pass lines 6–7 for cost and memory.” In §7.5 use “At 0% floor, omit the exploration panel. Steered and introductory tests can both score low.”
