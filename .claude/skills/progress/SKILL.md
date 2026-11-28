---
name: progress
description: Plain-English status of Sovran in one standard shape. Use when the owner types /progress or asks "status", "where are we", "is it running", "how's it going", "did we", "have you cracked it".
---

# Progress

1. Read `TRACKER.md` (phase, the four numbers, "Doing now", "Last done") and the top 3 rows of `BACKLOG.md` "Next".
2. If anything is running (a run, a build, helper agents, background jobs), check it is really alive and moving: its last output time, not just that the process exists. Say how long since it last made progress.
3. Reply in this shape and nothing else:

```
**Solved / not solved yet:** <one plain sentence on Phase 1: are speed, memory, learning and storage proven under control?>

- **Speed:** <seconds a round, or "not built"> (measured / estimate, where, when)
- **Memory and storage:** <memory peak; disk a round> (measured / estimate)
- **Learning:** <the learning number, or "not measured">
- **Running now:** <what is running and its last progress, or "nothing">
- **Next:** <the top job in "Doing now">

**Decision needed:** <one yes/no question, or "none">
```

Rules:
- Plain words. No code names, file paths or builder jargon unless the owner asked.
- A number with no fresh measurement says "estimate" or "last measured <when>".
- If a number got worse since the last measurement, say so first, in the "Solved" line.
- Do not change any file. If TRACKER.md is out of date, say so in "Decision needed".
