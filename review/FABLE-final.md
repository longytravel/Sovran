**Verdict: HAPPY**

**Blocker 1 (the gate could fail every configuration): fixed, yes.**
- Pass line 5 now caps the near-copy share under 5% and only reports R's share (§7.6; decision table near-copy row agrees).
- Pass line 6 now baselines at 10⁶, with the 10⁴ reading reported only (§7.6, Chapter 4 and step 1.5a agree).
- Calibration on seeds 101–105 is in "The landscape" and step 1.5a, before the hash. Those seeds do not clash with 1–30 or 41–70.

**Blocker 2 (free-count index had no budget): fixed, yes.**
- Memory: the 64 MB cache is in §0.4 and the totals re-add (0.94 GB normal, 1.46 GB peak, 3.13 GB full scale; 0.69 / 1.21 GB at 847 ideas).
- Disk: 24 B a test is in §0.5 and the totals re-add (1.02 KB a test; 58 GB at 50 M; 150 GB at 150 M). §5.3, §5.4 and Chapter 11 agree.
- Time: the "under 5 µs a pick" prediction is in Chapter 4 and §7.6.

**Contradictions created:** none blocking. DESIGN.md and CHOOSER-DECISION.md now state the same decision rule.

**Parked, one line:** step 1.2 predicts 1.02 MB a round, but the free-count index is first built in step 1.5a. Step 1.2 will therefore read about 24 B a test low, and step 1.7 gives the full figure.