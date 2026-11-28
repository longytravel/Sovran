# Backlog (later work, ranked top first)

A job moves to TRACKER.md "Doing now" when it starts. Each row names the number it moves.

## Next
| # | Job | Number it moves | Why |
|---|---|---|---|
| 1 | FIRST BUILD: one command that times a whole round and a restart against the frozen baseline, checks same picks, and prints pass/fail. Every later merge must pass it | seconds a round | Fixes were merged that made the whole round slower |
| 2 | A `/status` skill: the 5-bullet plain-English status in one command | none (owner time) | Status is the owner's most common request |
| 3 | A hook that blocks deleting anything a running process uses | keeps running | Clean-ups took live runs down before |
| 4 | A scheduled health check that writes one alert line when a run stalls (BRIEF §8 item 15) | keeps running | Runs sat stopped for hours unnoticed before |

## Parked (one line each: what, why parked, what would bring it back)
