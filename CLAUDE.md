# Sovran: working rules

Start with `START.md`, then `BRIEF.md`.

## Fresh start
- Work only inside this folder. Do not search, list or read other folders on
  this machine, other repositories, or any old system's code or notes.
- Anything needed from the old system arrives here as data only (for example
  the reference pack in BACKLOG row 1b). The lessons are already in BRIEF.md.

## Focus
- The goal is the mission in BRIEF.md: speed, learning, memory, storage,
  and one system shared by the backtester, search and robot.
- Before starting a job, name which number it moves. No number, no job.
- Rare edge cases get one line in BACKLOG.md under "Parked", unless they
  break the goal or a test. No review rounds on parked items.
- **Phase 1 first (BRIEF rule 18).** Until speed, memory, learning and
  storage are proven under control together, build only the search core.
  Robot, broker failures, limits, data upkeep and views wait in BACKLOG.md.
- **In Phase 1 a reviewer may block on three things only:** the measurement
  is real; the picks are the same; none of the four numbers got worse.
  Put those three questions at the top of every review brief. Anything else
  is one line in "Parked", never a prerequisite, never another round.

## Talking to the owner
- Say "solved" or "not solved yet" first, in plain words.
- Status is at most 5 bullets: what changed, did it work (one measured
  number), what is next, and any yes/no decision needed.
- Every number says whether it was measured end-to-end or is an estimate.
- No time estimates unless they come from the plan's own sizing.
- No internal code names or builder jargon in anything the owner reads.
- Owner messages are often short or have typos. Take the reading that fits
  the top job in TRACKER.md "Doing now". Ask one short question only when
  two readings would lead to different actions.
- `/progress` gives the standard status. Use the same shape for any status.

## Tracker and backlog
- TRACKER.md is the now page, max 40 lines: the four numbers, "Doing now"
  (max 5 rows) and "Last done" (max 3 rows; older ones are dropped, git
  history keeps them).
- BACKLOG.md holds all later work, ranked, plus "Parked". A job moves to
  "Doing now" when it starts and leaves when it is done or parked.
- Every job lives in one of the two files. Nothing lives only in a chat.
- Update TRACKER.md before ending any session, and before any context clear.
- When the owner says "Go" or "carry on", do the top row of "Doing now".

## Proof before claims
- `/prove` is the only judge of speed, memory, learning and storage.
  Improvement work runs through `/build-loop`.
- **Re-reading history is the old system's killer.** A normal round reads no
  stored history; a restart reads only its snapshot and a bounded log tail.
  `/prove` counts the bytes (by the operating system, deep vs shallow) and
  fails any change that reads more as the life grows.
- A speed fix counts only when a timed run of the WHOLE round, against the
  frozen baseline, is faster, with the same picks. Bytes saved or one
  faster function do not count.
- Check the measuring tool first: its clock, what it counts, and that it
  fails on a known-bad case.
- After every merge, re-time the whole round. A merge that makes it slower
  is reverted.

## Safety
- Before deleting or moving anything, check that no running process uses
  it. Never clean up what a live run or the robot needs.
- Stop helper agents and background jobs as soon as they finish. Check
  free memory and disk before starting more.
- **Clean up after every round of work and at the end of every session**
  (each job, build, merge or session): update TRACKER.md, stop
  every helper agent and background job it started, and delete its scratch
  files, worktrees and build folders. Keep only what is committed or listed
  in TRACKER.md or BACKLOG.md as needed. Check nothing running uses a file before deleting.
- Never restart a live run on new code without a short smoke test first.
- Heavy helper jobs run at low priority, one at a time, so they never slow
  the robot.

## Helpers
- When starting a team of helpers, list every lane by name and check each
  one received its brief.
