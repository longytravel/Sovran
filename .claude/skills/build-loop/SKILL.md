---
name: build-loop
description: Improves one of Sovran's four core numbers (speed, memory, learning or storage) by finding what costs it most, sending helpers to fix the top causes, and keeping only fixes that pass /prove. Use when the owner types /build-loop, optionally with speed, memory, learning or storage, or says "make it faster", "cut memory", "make it learn better", "cut disk".
---

# Build loop

Argument: `speed`, `memory`, `learning` or `storage`. With none, pick the number furthest from its Must target in `TRACKER.md` (worst first).

## 1. Baseline
Run `/prove` on the current version. If the proof command is not built, the loop's only job is to build it (BACKLOG.md row 1). Do that, then start again.

## 2. Find what costs the number most (measure, never guess)
| Target | How to find the cost |
|---|---|
| Speed | Profile a whole normal round and a restart round on the running code. Rank by share of wall seconds. Look first for anything that re-reads or redoes history. |
| Memory | Peak and growth by component across a long run and a restart. Rank by share of the peak and of the growth. |
| Storage | Bytes written per round, by what writes them, and what is kept that nothing reads. |
| Learning | Where tests are wasted: repeats, near-copies, never testing near the best, slow use of new results. Measure against matched random picking. |

List the top 3 causes with their measured share. Drop anything worth under about 5% of the number.

## 3. One helper per cause
- Own worktree each. Files must not overlap. At most 3 helpers at once, and check free memory first.
- Each brief, in this order: the three review questions (measurement real, picks same, no number worse); the number and the measured cause; the `/prove` PASS rule; "edge cases go on one line in BACKLOG.md Parked"; "stop after 3 failed tries and report"; "commit when /prove passes, do not merge".
- Confirm each helper received its brief.

## 4. Keep only what passes
- Each result runs `/prove`. FAIL: throw it away and add one line to BACKLOG.md "Parked" (what, measured result).
- PASS: merge ONE at a time, then run `/prove` again on the merged version. If anything got worse, revert that merge.

## 5. Clean up, record, report
- Stop every helper and background job. Remove worktrees. Delete scratch and build folders, after checking nothing running uses them.
- Update `TRACKER.md` (the four numbers, "Last done").
- Report in the `/progress` shape: the target number before → after, measured.

## 6. Repeat or stop
Repeat from step 2 until the target meets its Must number, or two loops in a row find nothing worth 5% or more. Then stop, report, and name the next-worst number.
