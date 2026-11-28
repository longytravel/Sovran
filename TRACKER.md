# Tracker

The only list of work. Update before ending any session.

## The four numbers (last measured: where and when)
| Number | Must (BRIEF §6) | Now | Measured how |
|---|---|---|---|
| Seconds a round | see BRIEF §6 | not built | - |
| Memory | see BRIEF §6 | not built | - |
| Disk a round | see BRIEF §6 | not built | - |
| Learning | see BRIEF §6 | not built | - |

## Doing now
| Job | Number it moves | Who | Status |
|---|---|---|---|
| Write the design and specification (BRIEF §8) | all four | - | not started |

## Next, once the first code runs
| Job | Why |
|---|---|
| FIRST BUILD: one command that times a whole round and a restart against the frozen baseline, checks same picks, and prints pass/fail. Every later merge must pass it | Fixes were merged that made the whole round slower |
| A `/status` skill: the 5-bullet plain-English status in one command | Status is the owner's most common request |
| A hook that blocks deleting anything a running process uses | Clean-ups took live runs down before |
| A scheduled health check that writes one alert line when a run stalls | Runs sat stopped for hours unnoticed before |

## Done
| Job | When |
|---|---|
| Rule hooks: session-start tracker check, per-message reminder, end-of-round clean-up and tracker check (`.claude/hooks/`) | 2026-11-28 |

## Parked (one line each)
