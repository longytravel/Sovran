Verdict: NOT HAPPY

1. **The winner rule can fail even when a chooser passes.** If P alone passes, §7.6 step 3 has no eligible idea layer. An untested combination also needs 27 successful seeds from ten. G changes both the allocator and the floor, so its comparison with T cannot settle the floor question. Replace the candidate list and selection steps 1–4, including their references in step 1.5a and the decision table, with:

   “On the same 30 seeds, test all four idea rules with each within-idea searcher and each floor (0% and 10%), plus R. Compare floors with allocator and searcher held fixed. Apply Holm across all 16 comparisons with R. Only complete configurations passing all nine lines qualify. If none qualify, stop. Among passers, identify the highest median final planted share. Retain challengers within 5% of that leader or indistinguishable from it by the specified paired test. Freeze the retained configuration with the lowest median across cost seeds of its deep p99. Break exact ties by the precommitted order T, U, G, C, then card before parzen, then 10% before 0%.”

2. **Finding another peak in a known idea cannot satisfy the brief’s stall target.** Replace the §11.1 claim equating pass line 4 with that target, and step 1.5b’s proof text, with:

   “Report peak discoveries separately. On input 4’s fixed landscape, count each planted idea once, at its first qualifying discovery. Every 500-round block starting below 90% coverage must yield a new planted idea. Also report the 95% stretch.”

3. **A bounded membership check does not bound the search for an unused setting.** With one free setting in a grid of N, uniform rejection takes N draws on average. A legal 5-by-5 grid also cannot supply 50 distinct introductory tests. Replace §7.1’s retry and introduction rules for all candidates with:

   “Reserve introductions up to the lesser of 50 and the legal grid size. Exclude exhausted ideas. After eight rejected proposals, draw a uniform rank among free legal settings. Resolve it using free counts in a fixed-key-width disk radix index, reserving outstanding picks atomically. Bound traversal by key width and resident pages by a fixed cache. Charge index updates, disk and cold reads to the cost runs, including nearly exhausted grids.”

4. **The evidence overstates two decisions.** Replace the decision table’s named surrogate exclusions and rank-weighting rationale with:

   “Exclude Optuna’s checked history-dependent paths and any implementation that refits all observations. HEBO-specific scaling is unmeasured, the Ax-specific bound is unsupported, and BOHB’s per-pick growth is unsourced (optimisers 30, 38, 43; bandits 31). Park BOHB pending a validated cheap fidelity. Rank weighting is our card heuristic. The five-domain CMA-MAE comparison did not isolate parent weighting.”

5. **P’s active-rule elites can omit the new rule’s historical winners.** Replace §7.1’s P switch sentence with:

   “For warm rules maintain each rule’s own elites and exact windowed study state. For a cold switch, replay stored summaries in serial order through the same rebuild boundaries with the new rule. Verify the next picks against independent replay before activation and charge all warm states to the memory budget.”

6. **T can produce invalid allocation weights.** A Gaussian draw can be negative, and all estimated top-100 exceedance probabilities can be zero. Replace §7.1’s proportional allocation sentence with:

   “Clamp each draw to [0,1] before multiplying by its exceedance probability. Allocate among eligible ideas with remaining capacity. When their weights sum to zero, draw uniformly among them. If the 5% cap prevents filling the epoch, issue a shorter epoch.”
