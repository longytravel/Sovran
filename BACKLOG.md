# Backlog (later work, ranked top first)

A job moves to TRACKER.md "Doing now" when it starts. Each row names the number it moves.

## Next
| # | Job | Number it moves | Why |
|---|---|---|---|
| 1 | FIRST BUILD: the proof command that `/prove` runs. It measures all four numbers (whole-round and restart seconds, memory peak and growth, disk a round, learning), the pick hash, and the **re-read alarm** (bytes of stored history read by a normal round and by a restart, counted by the operating system, at a shallow and a deep point) on a fixed workload, and prints them as one line. Name it in TRACKER.md "Proof command". Every later merge must pass `/prove` | all four | Fixes were merged that made the whole round slower |
| 1b | The reference pack (BRIEF §3 input 2): golden cases for every part (settings and prices in; trades, costs and scores out), made by running the OLD engine. Made in the old project, then copied here as data only. Needed before any part is rebuilt | one system | Rebuilt parts are judged by "same trades" against it |
| 2 | A hook that blocks deleting anything a running process uses | keeps running | Clean-ups took live runs down before |
| 3 | Phase 1, once the first long run exists: a `/watchdog` skill + scheduled check every 10 min. It spots a stalled or dead run, low disk or memory and leftover jobs; does only safe fixes itself; writes a short morning summary (BRIEF §8 item 15) | keeps running | Runs sat stopped for hours unnoticed before |
| 4 | Phase 2, with the robot: a `/robot-check` skill. It replays each day's demo trades against the backtester, tags every mismatch by cause (timing, stop, fill, broker limit, missing bar), checks the checker on hand-checked cases first, and fixes the biggest cause the `/build-loop` way. Never restarts the live robot without the owner's yes | robot match rate | Live-vs-backtest mismatches were found late and mis-measured before |

## Parked (one line each: what, why parked, what would bring it back)
