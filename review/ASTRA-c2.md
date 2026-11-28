Verdict: NOT HAPPY

1. Re-rank every original — fixed yes. §6.2 still says every score comes from the stored row. Replace that sentence with “The scoring part computes each score from retained observations or, when insufficient, from replay. Store it against the original serial.” In step 2.1 replace “every original replayed and counted for other rules” with “every original scored and each necessary replay counted.”
2. Next picks follow the rule — fixed no. §6.4(6) publishes replay scores without rebuilding chooser state. Replace its publication sentence with “Through the frozen serial, rebuild all rule-dependent chooser state from the new scores and stored sketches in serial order. Commit ranking and state together before issuing picks.”
3. Every switch counts, including returns — fixed yes.
4. Bounded memory and local disk — fixed no. Repeated touches can keep partitions local indefinitely under §5.2. Replace its sealing rule with “Seal each partition generation at checkpoint. Route later writes to bounded local deltas. Verified sealed generations remain eligible to move regardless of recent access. Stream cold partitions and rows through the 2 GB staging budget.”
5. Phase 1 first — fixed yes. Steps 2.3–2.4 still require robot replay and takeover before step 2.5 builds the host. Replace their robot milestones with “At step 2.5, after building the host, verify catalogue-wide replay and time robot takeover before deployment.”
6. Real-fill tolerances and miss counting — fixed yes.
7. Exact net profit and final balance — fixed yes.
