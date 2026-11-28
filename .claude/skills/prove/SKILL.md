---
name: prove
description: The referee for Sovran's four core numbers. Times a whole round and a restart, measures memory, disk and learning, checks the picks, and gives one PASS or FAIL against the last good version. Use after any change, before any merge, before any claim that something got faster, lighter or smarter, and when the owner types /prove.
---

# Prove

Nothing is "faster", "lighter", "smaller" or "learns better" until this says PASS.

## 0. Is the proof command built?
Read the "Proof command" line in `TRACKER.md`. If it says "not built", stop and reply:
"Not provable yet: the proof command is not built. It is the first Phase 1 job (BACKLOG.md)." Do nothing else.

## 1. Check the measuring tool first
- Run the baseline twice. The gap between the two runs is the **noise band** for each number. Report it.
- Confirm the clock is wall-clock for the WHOLE round (not one function), and that a known-bad build (one made slower or leakier on purpose) FAILS.
- Record machine load, and whether a laptop is on battery. A run on battery or under other heavy load does not count.

## 2. Run baseline and candidate on the same fixed workload
The baseline is the last version marked PASS in `TRACKER.md`. Measure each:

| Number | What exactly |
|---|---|
| Speed | Whole-round wall seconds: a normal round, a restart round, and both at a shallow and a deep point in a life |
| Memory | Peak real memory of all processes together, and growth per 1,000 rounds |
| Storage | Disk written per round, and total on the main machine |
| Learning | The learning benchmark from BRIEF §6 (or the agreed short check, named in TRACKER.md), against matched random picking |
| Same picks | The choices made, compared exactly (a hash of every pick in order) |
| **History reads (re-read alarm)** | Bytes read from stored history (results, logs, indexes, snapshots) by a normal round and by a restart, counted by the operating system for the whole process tree, not by the code's own logging. Measured at a shallow and a deep point |

## 3. The PASS rule
- **Speed, memory or storage change:** the picks are identical, the target number improves by more than the noise band, and no other number is worse by more than its noise band.
- **Learning change:** the picks may change. Learning must beat the baseline on the benchmark and beat matched random picking, and speed, memory and storage must not get worse beyond their noise band.
- **Any change, always:** a normal round reads **no** stored history, and a restart reads no more than its
  fixed snapshot plus its bounded log tail. If either number is higher at the deep point than at the shallow
  point, that is a re-read: **FAIL**, whatever the timings say. Small lives can hide a re-read in the clock;
  the byte count cannot hide it.
- Anything else is **FAIL**. One faster function, or fewer bytes, is not a PASS.

## 4. Record and report
- On PASS: update the four numbers in `TRACKER.md` (value, measured, where, when) and mark this version as the new baseline.
- On FAIL: change nothing in `TRACKER.md` except a one-line note in "Last done" if it was a merge candidate.
- Reply in the `/progress` shape. The "Solved" line says **PASS** or **FAIL** and the one number that decided it, then each of the four numbers: baseline → candidate, with the noise band.
- Clean up: stop every process this run started and delete its scratch output.
