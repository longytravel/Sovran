| # | Reviewer | Blocker | Where applied |
|---|---|---|---|
| 1 | ASTRA 1 | Re-rank every past result under a rule that needs re-runs | 6.4(6); 6.3 last row; Ch. 13 step 2.1; Ch. 14 "Switch at depth" |
| 2 | ASTRA 2 + NEON 1 (merged) | Next picks follow the new rule. Every row keeps a trade-overlap signature, as a 64-byte MinHash in the row header. Elite sketches are held in memory | 0.1, 0.4, 0.5, 0.7; Ch. 4; 5.1–5.4; 6.2, 6.4(1–5); 7.2; 10.1–10.2; 11.1, 11.3; Ch. 12 |
| 3 | ASTRA 3 + NEON 2 (merged) | Every switch, including a return to an earlier rule, raises the luck line | 6.5; Ch. 14 "Switch is counted" |
| 4 | ASTRA 4 | Bounded memory and disk: fixed resident cache, partitioned exact index, wider move eligibility, staging inside 200 GB, cold-partition timings | 0.1, 0.6, 0.7, 0.8; Ch. 4; 5.2, 5.4, 5.5, 5.6; 7.2; 10.1–10.2; 11.1, 11.3; Ch. 13 steps 1.2, 1.3, 2.13; Ch. 14 "Move and restore"; 15.2; Appendix B |
| 5 | ASTRA 5 + NEON 3 (merged) | Phase 1 first: robot replay check and limits exam move to Phase 2 | 0.8; 2.4; 5.6 intro; Ch. 13 steps 1.1, 2.5, 2.11; Ch. 14 "Limits" and "Trusted results reproduced" |
| 6 | ASTRA 6 | Proposed real-fill tolerances | 8.3 |
| 7 | ASTRA 7 | Exact net profit and final balance from a stored ending balance | 6.2 header; 6.3 first row; disk arithmetic (0.5, 5.3, 5.4, 11.1) |
| 8 | NEON 1 | (see row 2) | — |
| 9 | NEON 2 | (see row 3) | — |
| 10 | NEON 3 | (see row 5) | — |
