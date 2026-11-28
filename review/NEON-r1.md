Verdict: NOT HAPPY

All 15 Section 8 items are present and the speed, memory, disk, and robot budgets meet every Must target, with three blocking defects against fixed rules 5 and 18:

### 1. Good-only MinHash trade sketches break zero-rerun scoring switches and per-idea memory/flat-work arithmetic

**Breaks:** Fixed Rule 5 (*the scoring choice*), §6 *Scoring switch*, §7 *Switch at depth* (summary-computable rule switches must re-rank 50 M results with zero backtest re-runs and yield next picks matching independent scoring), and §6 *Flat with depth* / Ch. 0.4 memory arithmetic.

Ch. 5.2 saves 256 B MinHash sketches for **good results only** in a disk side table, while Ch. 6.2 omits them from the summary row and Ch. 7.2 uses them to exclude near-copies from elites and unique good-counts. Switching mid-life to another summary-computable rule (e.g., default Sharpe with its 50-trade floor to Net Profit or monthly R²) promotes rows with no MinHash sketch; rebuilding elites and good-counts then either needs backtest re-runs (breaking Rule 5) or skips near-copy filtering on newly-good rows (making next picks depend on prior rule history, failing independent-scoring verification). Moreover, 32 elites × 256 B = 8 KB/idea exceeds the 7 KB active and 4 KB warm per-idea budgets before counting elites (1.6 KB) and histograms, while reading all earlier good sketches from disk in normal rounds violates Ch. 0.1/Ch. 4 flat work.

**Exact replacement text:**
- **Ch. 5.2 (`Trade sketch` row):** `| Trade sketch | 64-byte b-bit MinHash (64 × 8-bit buckets) | Forever (in summary row header) | Result store, main machine |`
- **Ch. 6.2 (Header, final bullet):** `- an exact-trade hash and a 64-byte b-bit MinHash sketch (64 × 8-bit buckets), so near-copy filtering works across any summary-computable switch with zero re-runs.`
- **Ch. 0.5 / 5.4 / 6.2 / 6.4 / 11.1 storage & scan arithmetic:** `Row ≈ 814 B compressed (+64 B); disk ≈ 0.99 MB/round (< 1 MB stretch); 50 M rows = 40.7 GB (≈ 56 GB total, ≤ 60 GB stretch); 150 M total ≈ 146 GB (≤ 200 GB must); cold-switch scan = 40.7 GB ÷ 1.5 GB/s ≈ 27 s NVMe / ≈ 76 s SATA.`
- **Ch. 0.4 (Chooser & Warm rows):**
  `| Chooser state, active rule: 10,000 ideas × 9 KB (adds 32 × 64 B elite sketches) | 90 MB | No (fixed per idea) |`
  `| Warm rule states: 3 more rules × 10,000 × 6 KB (adds 32 × 64 B elite sketches) | 180 MB | No |`
  *(Normal private ≈ 0.88 GB; peak private ≈ 1.40 GB; full-scale peak ≈ 3.07 GB < 6 GB must; checkpoint dirty pages ≤ 307 MB ≈ 0.3 s every 10 rounds.)*
- **Ch. 7.2 (`Near-copy`, first bullet):** `- A good result is a near-copy if one of the idea's 32 kept elites has estimated trade overlap ≥ 0.90 (from its in-RAM 64-byte b-bit MinHash sketch, zero disk reads) and score within 0.05.`

### 2. Proposed luck-line default fails to count repeated rule switches

**Breaks:** Fixed Rule 5 (*Every switch counts toward the luck line*) and §7 *Switch is counted*.

Ch. 6.5 proposes `effective trials = unique tests × the number of distinct rules ever used for ranking in this life`. Switching A → B → A leaves distinct rules at 2, adding zero to the luck line.

**Exact replacement text (Ch. 6.5, final sentence):**
`Proposed default, for the owner to confirm: effective trials = unique tests × (1 + the number of rule switches in this life), so every switch—including returning to an earlier rule—raises the luck line.`

### 3. Search `Limits` scheduled in Phase 1 violates Rule 18

**Breaks:** Fixed Rule 18 (*Phase 1 first*), which explicitly assigns `limits` to Phase 2 (*build none of them until Phase 1 passes, unless one blocks a Phase 1 test*).

Ch. 14 tags `Limits` as `(P1 for the search, P2 for the robot)`, Ch. 0.8 omits `limits` from "Not built in Phase 1", and Ch. 13 assigns it to no Phase 2 step. Limit-exhaustion injection blocks no Phase 1 test.

**Exact replacement text:**
- **Ch. 0.8 (`Not built in Phase 1`, add):** `- limit-exhaustion handling, watermarks, and overflow queues (built and tested in Phase 2);`
- **Ch. 14 (`Long life`, `Limits` row, first column):** `Limits (P2)`
- **Ch. 13 (Phase 2, Step 2.11, `Proves` column):** `Detection times; search and robot Limits exam (lowered thresholds and injected exhaustion)`
