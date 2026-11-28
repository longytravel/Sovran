# How to deliver the design (do this when the owner says "Go")

Goal: `DESIGN.md`, the detailed design and specification that BRIEF.md §8 asks for.
Written by Opus through the owner's API credits, checked by Astra and Neon until both say HAPPY, then
an overview check and the final answer by Fable.

**Models (owner, fixed):** writer and merger **Opus 5.5 high** (`claude-opus-5-5`, effort high, API);
**Astra 6.2 high** (Codex); **Neon max** (`gemini-4-neon-xhigh`, the highest Neon level);
**Fable 5.2 high** (`claude-fable-5-2`, effort high, API; it always thinks) for the overview and final review.
A design, not code. Phase 1 chapter first (BRIEF rule 18 and §8 item 13).

## 1. Set up the API credits (once)
- `python -m venv .venv` then `.venv\Scripts\pip install anthropic`. Add `.venv/` to `.gitignore`.
- The key is in the Windows user environment variable `ANTHROPIC_CREDITS_KEY`. Every request also sends
  the header `anthropic-workspace-id` set to the user environment variable `ANTHROPIC_CREDITS_WORKSPACE`.
  Read both from the environment (or `HKCU\Environment` if the shell does not have them).
- NEVER print, log or commit the key. NEVER set `ANTHROPIC_API_KEY`.
- Write the script at `tools/api.py`. Stream every call. Before each call, run `count_tokens` and refuse
  to send if the worst case is over that step's cap. Print model, tokens in/out and cost after each call.
  Effort high on every call, `max_tokens` 128000. Prices per million tokens in/out: Opus $4/$20, Fable $8/$40.
  If a reply stops at `max_tokens`, split that step by BRIEF §8 item and run again.
- **Budget: $40 in total for the whole job.** Stop and ask the owner before going over.

## 2. Write
1. **Write:** Opus gets BRIEF.md only and writes `DESIGN.md`, answering every item in §8, in that order,
   opening with the Phase 1 chapter (how speed, memory, learning and storage stay under control, with arithmetic).
2. **Self-check:** a second Opus call gets BRIEF.md and DESIGN.md. It lists every §8 item and
   §7 exam test that the design misses or gets wrong, then outputs the fixed DESIGN.md. Keep both versions.

## 3. Astra and Neon check
Write `review/REVIEW-PROMPT.md`: judge DESIGN.md against BRIEF.md only. In at most 700 words:
verdict HAPPY or NOT HAPPY; for each NOT HAPPY point, the BRIEF rule or target it breaks and the exact
replacement text. Block only on: a §8 item missing; a target the design cannot meet, shown with
arithmetic; a broken fixed rule (one system, scoring choice, Phase 1 first). Style points are not blockers.

- **Astra** (Codex), from this folder:
  `codex exec --skip-git-repo-check -C "C:/Users/User/Projects/Sovran" -m gpt-6.2-astra -s danger-full-access -c model_reasoning_effort="high" "You are ASTRA. Read review/REVIEW-PROMPT.md and follow it. Write ONLY review/ASTRA.md. No other file changes, no commits." > review/astra.log 2>&1`
  Read the log header 20 s after launch (model, sandbox, effort). Run it in the background.
- **Neon** (Gemini), from this folder:
  `AGY_CLI_DISABLE_AUTO_UPDATE=true "$LOCALAPPDATA/agy/bin/agy.exe" -p "You are NEON. Read the file review/REVIEW-PROMPT.md in this workspace and follow it, reading the files it names. Reply with your answer only, in Markdown." --model gemini-4-neon-xhigh --output-format text > review/NEON.md 2> review/neon.err`
  If Neon returns nothing because file reads were denied, tell the owner; the fix is adding this folder
  to `trustedWorkspaces` in `~/.gemini/antigravity-cli/settings.json` (owner's OK first).
- Run both at the same time.

## 4. Merge and confirm
1. An Opus call gets BRIEF.md, DESIGN.md and both reviews. It applies every blocker, using the reviewer's
   text where possible. Where the two disagree, it meets both (the stricter number). It outputs a
   change log (`review/MERGE-LOG.md`), then the full DESIGN.md.
2. Astra and Neon each check ONLY their own blockers: HAPPY or NOT HAPPY plus exact remaining text.
3. Repeat step 4 until both are HAPPY, at most 3 rounds. If still NOT HAPPY after 3, report what is left.

## 5. Fable overview check
Once Astra and Neon are both HAPPY, Fable (API) gets BRIEF.md, DESIGN.md and every review and merge log.
It judges the WHOLE design, in at most 900 words:
- Does it hang together as one system, and will it deliver the mission (speed, learning, memory, storage)?
- Is the Phase 1 chapter's arithmetic believable? Which predicted number is most likely to be missed, and why?
- The three biggest risks the reviewers missed.
- Verdict HAPPY or NOT HAPPY, with exact replacement text for each blocker. Same blocker rules as step 3.
Save as `review/FABLE.md`. If NOT HAPPY: Opus merges Fable's blockers (as step 4.1), then Astra and Neon
check only that the change broke none of their points, then back to Fable. At most 2 rounds.

## 6. Fable final answer
Fable (API) writes `FINAL.md` for the owner, under 500 words, plain words, no jargon:
- "Ready to build" or "not ready", first.
- The design in five sentences: the language(s), how one system works, how the four numbers stay under control.
- The predicted four numbers against Must and Stretch, each marked predicted.
- The three biggest risks and the first three build steps.
- Each reviewer's final verdict, and total API spend.

## 7. Finish
- Commit `DESIGN.md`, `FINAL.md`, `review/`, `tools/api.py` by path. Push.
- TRACKER.md: move this job to "Last done"; the next "Doing now" is BACKLOG row 1 (the proof command).
- Report to the owner: paste FINAL.md.
