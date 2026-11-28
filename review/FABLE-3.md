**Verdict: HAPPY.** No section 8 item is missing, no fixed rule is broken, and I cannot show with arithmetic that any must is out of reach. Start step 1.1. There are no blockers, so there is no replacement text; everything below is parked, with the step it must be settled before.

## Does it hang together, and will it deliver?

Yes, it is one system. One parts crate, one runtime, one input builder and one cost part serve three hosts. Scoring is a setting, and Phase 1 builds only the search core.

- **Speed:** the must is safe (15 s planned against 120 s).
- **Memory:** the must is safe (about 3.8 GB with FABLE-2's dirty pages, against 6 GB).
- **Storage:** both musts are safe; both stretches are doubtful.
- **Learning:** this is the weak leg, and the only must with no margin.

Two agreed fixes were never applied: ASTRA c4's wording (0.1 and the "Flat with depth" row) and FABLE-1's "declare 2 s as the late line". Apply both.

## Is the Phase 1 arithmetic believable?

The sums re-add. The time, memory and disk musts survive a threefold error in the assumptions.

**Most likely missed: disk a round (0.996 MB).** I agree with FABLE-1 and go further.
- The row is 1.45 KB raw, and the figure assumes 2× compression of noisy numbers.
- At 1.3× the row is about 1.25 KB, a round is about 1.4 MB, and 50 M results take about 78 GB.
- Both stretches go; both musts hold.

**Most costly if missed: learning, "4–5 of 5 seeds".**
- The better old chooser cleared 1.80 on one seed of two.
- A chooser that clears it on half of seeds passes 4-of-5 only 19% of the time (6 ÷ 32).
- At 80% a seed it still fails about one exam in four (pass 74%).
- The design gives no arithmetic for expecting better, and the two-seed gate before the exam cannot tell 50% from 80%.
- Tell the owner these odds before the exam seeds run.

## Three biggest risks the others missed

1. **Speed turns "flat per round" into a calendar.** At the predicted 5.7 M tests a day:
   - the 847-idea world ("a few thousand rounds") is used up in under a day (4,000 × 15 s ≈ 17 hours);
   - 50 M results arrive on day 9, and the filter's 160 M capacity on day 28;
   - moves begin at 170 GB around day 31, and about 5 GB a day (150 GB a month) then leaves the machine for good;
   - from then on, checkpoint folds must fetch cold index partitions back.

   The brief's own lesson is that a second disk moves growth and does not stop it. Appendix B parks move-off as "only above 150 M", which is week four.

   Fix: the Phase 1 gate report states days to each limit at measured throughput. Before the long life starts, the owner chooses a larger filter (2.9 GB of memory headroom exists), proof option A, or a throughput cap.

2. **The match judge drifts from the robot after the first miss.** Merge f2 made the judge one continuous backtest that is never restarted.
   - After any miss, judge and robot hold different positions (input 11).
   - The judge's next entry is then "missing" and the robot's is "extra", so one root miss can count twice or more.
   - Long-holding ideas may never realign.
   - The best case in 11.2 is 0.67% root misses. Doubled, that is 1.3%, under the 99% on-time must.

   Fix, to sign with the 8.3 tolerances: "After each counted miss, the judge's own-position view is reset to the robot's recorded position. Every reset is counted and reported."

3. **The life exists once.** Rows, index, snapshots, ledger and every old build sit on one disk until 170 GB.
   - Losing that disk loses the life, which rule 7 exists to prevent.
   - Rebuilding means re-running every test (9 days at 50 M) with builds that were on the same disk.

   Fix (step 2.11): ship sealed segments, snapshots, the ledger and builds to second storage daily from day one, not from 170 GB.

## Parked (one line each)

- **Before step 1.7:** prices for the 21 extra pairs, and what a pick slot does when an idea is exhausted (FABLE-1); otherwise Phase 1 cannot pass.
- **Before step 1.6:** the practice window input 4 used, and the per-idea cap (FABLE-2).
- **Near-copy band:** "score within 0.05" depends on the score scale and means nothing under net profit; declare it per rule in 6.1.
- **Margin:** 114–300 ideas each size from one shared balance; measure margin use in step 2.9.
- **Intent ids:** brokers can rewrite or truncate order comments, so reconcile by magic number and returned ticket as well; test this in step 2.7.
- **Earlier parked lists:** FABLE-1's and FABLE-2's parked items stand, especially the all-M1 round, the index-fold budget and the idea-count cap.