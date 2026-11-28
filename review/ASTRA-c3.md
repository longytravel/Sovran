Verdict: NOT HAPPY

1. Re-rank every original — fixed yes. §6.2 attaches each score to its original serial. Step 2.1 counts each necessary replay.
2. Next picks follow the rule — fixed yes. §6.4(6) rebuilds chooser state in serial order and commits it with the ranking before issuing picks.
3. Every switch counts, including returns — fixed yes (§6.5).
4. Bounded memory and local disk — fixed no. Under §5.2, a verified partition can move immediately after a checkpoint. A new key in its range can pass the repeat filter without a lookup. The next checkpoint must read the cold partition to fold in that key, but §5.5 permits fetching it only for a possible repeat. Replace the sentence beginning “A cold index partition is fetched” with “Fetch a cold index partition through the 2 GB staging budget when a possible repeat needs confirmation or a checkpoint must fold new keys into that partition.”
5. Phase 1 first — fixed yes. Step 2.5 verifies catalogue-wide replay and times takeover after the host is built and before deployment.
6. Real-fill tolerances and miss counting — fixed yes (§8.3).
7. Exact net profit and final balance — fixed yes (§6.3).
