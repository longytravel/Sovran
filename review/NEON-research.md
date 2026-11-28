Verdict: NOT HAPPY

Four blockers (no candidate grows cost/memory with history):

**1. Unsupported exclusions (`review/CHOOSER-DECISION.md`, Rows 1, 13)**
Excluding BOHB and Ax/HEBO as history-refitting surrogates cites NOT SUPPORTED/unsourced claims: `optimisers #43` (BOHB, NOT SUPPORTED; `bandits #31`, NO SOURCE), `optimisers #38` (Ax O(n³), NOT SUPPORTED), `optimisers #30` (HEBO unmeasured). Only `GPSampler`/`BoTorchSampler` have SUPPORTED O(n³) (`scaling`, 4.4 blog). Park BOHB via `bandits #27`/`#29`.

**Replacement:**
- **Row 1 col 1:** `**Do not use Optuna or history-refitting GP surrogates** (GPSampler, BoTorchSampler; HEBO unmeasured)`
- **Row 1 col 3:** `scaling: table (TPE O(d·n·log n), GP O(n³)), SUPPORTED, B; 4.4 blog (GPSampler/BoTorchSampler O(N³)), SUPPORTED, C; RandomSampler O(d+n), SUPPORTED, B; #6777 (60→170 ms), SUPPORTED, C; JournalStorage snapshot, SUPPORTED, C. trading #34–35: rustuna history-dependent, SUPPORTED, B. optimisers #30: HEBO unmeasured, PARTLY, C`
- **Row 13:** add `BOHB` to Parked; append `bandits #29: BOHB is BO+Hyperband (PARTLY, A; needs cheap fidelity, bandits #27, SUPPORTED, A).`

**2. Broken winner rule (`DESIGN.md` §7.6, steps 2–4)**
If only `P` passes, Step 3 has no passers in `{C,T,U,G}`. Step 4 runs 10 seeds yet requires "pass lines 3–9" (27/30 in line 4 is impossible) and omits cost runs (1–3) for lines 6–8. Step 2 lacks a tie-break.

**Replacement (steps 2–4):**
- `2. **Within-idea (T vs P).** Sole passer wins. If both pass, higher median share wins if ≥5% higher and paired two-sided p<0.05; else lower p99 cost at 10⁷ (tie: T). Neither passes: use card.`
- `3. **Idea layer (C,T,U,G).** If none passes (only P passed), freeze P. Else highest median share leads; passers <5% behind or p≥0.05 contend; lowest p99 cost at 10⁷ wins (within 10%: T,U,G,C).`
- `4. **Combination.** Pair Steps 3 and 2; if run, freeze. Else run landscapes 31–40 (paired with R and best tested passer: highest median share, ties by lower p99 cost then T,U,G,C,P) plus cost runs 1–3. Freeze only if median share ≥1.5× R (one-sided p<0.01), best>R on ≥8/10 seeds, lines 3 and 5–9, line 4 on ≥9/10, and share within 5% of that passer; else freeze that passer.`

**3. Un-pre-registered swap after freeze (`DESIGN.md` Ch. 12, Step 1.6)**
Swapping to "next-ranked passer" on "2 practice real seeds" lacks pass/fail rules, a §7.6 ranking, and a stop rule—breaking the 1.5b freeze and `BRIEF.md` "Fair comparisons".

**Replacement:**
- **Ch. 12 Risk 2:** `Chosen by 7.6 and frozen at 1.5b after input 4's landscape, before any real seed.`
- **Ch. 12 Risk 4:** `No post-freeze swapping on real seeds. If 1.6 fails, Phase 1 stops and reports; changes need new pre-registration and fresh seeds.`
- **Step 1.6 Build:** `Five real 847-idea exam seeds plus matched random for the frozen 1.5b chooser, under a dated comparison rule.`

**4. Broken Rule 5 / Scoring switch for `P` (`DESIGN.md` §0.4, §7.1)**
`P`'s 256-test window stores only the *active* rule's 32 elites and 6 offered-rule scores—breaking custom summary rules (Rule 5) and dropping the new rule's elites (`BRIEF.md` §6).

**Replacement:**
- **§0.4 (`parzen` bullet 1):** `Each idea keeps a shared 224-test ring (32 B settings + 4 warm scores, ≈11 KB); each rule keeps its 32 elite settings/scores.`
- **§7.1 (`parzen` memory/switches):** `**Keeping memory flat.** Rebuild each study every 256 idea tests from the active rule's 32 elites plus the 224-test ring in serial order. **Rule switches.** Warm switches rebuild from that rule's 32 elites plus the ring in serial order. Cold summary-computable (including custom) or replay switches rebuild the new rule's 32 elites and score the ring during §6.4.4/§6.4.6 (zero summary re-runs), then rebuild studies in serial order before commit.`
