Verdict: NOT HAPPY

1. Re-rank every original — fixed yes (§6.2).
2. Next picks follow the new rule — fixed yes (§6.4).
3. Every switch counts, including returns — fixed yes (§6.5).
4. Bounded memory and local disk — fixed yes (§5.5). Both repeat checks and checkpoint folds can fetch a cold partition within the 2 GB staging budget.
5. Phase 1 first — fixed yes (step 2.5).
6. Real-fill tolerances and miss counting — fixed yes (§8.3).
7. Exact net profit and final balance — fixed yes (§6.3).

One contradiction remains. Even with zero possible repeats, a checkpoint may now read a cold partition to fold in a new key. Two passages still say only repeats trigger reads.

In §0.1, replace the three sentences beginning “History lives” with “A normal round appends result rows. It reads the exact tested-setting index to confirm possible repeats and, at checkpoints, to fold new keys into the partitions they touch (§5.2).”

In the “Flat with depth” row, replace the sentence beginning “No per-round step” with “Each possible repeat needs at most one partition lookup. Each checkpoint folds at most 10,000 new keys and reads only the partitions they touch, each at most 1 MB (Chapter 4).”
