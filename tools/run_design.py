"""Unattended design run (DESIGN-RUN.md), no Claude Code session needed.

Opus 5.5 high (API credits) writes and merges; Astra 6.2 high (codex) and Neon max (agy) check;
Fable 5.2 high (API credits) gives the overview and the final answer. Budget-capped, resumable
(finished steps are skipped on a rerun), logs to review/run.log.

    .venv\\Scripts\\python.exe -I tools\\run_design.py          # run
    .venv\\Scripts\\python.exe -I tools\\run_design.py --dry    # checks only, spends nothing
"""
import json, os, re, shutil, subprocess, sys, time, datetime, pathlib, winreg
import anthropic

ROOT = pathlib.Path(__file__).resolve().parents[1]
REV = ROOT / 'review'
REV.mkdir(exist_ok=True)
LOG = REV / 'run.log'
SPEND = REV / 'spend.json'
BUDGET = 40.0
DRY = '--dry' in sys.argv
OPUS, FABLE = 'claude-opus-5-5', 'claude-fable-5-2'
PRICE = {OPUS: (4, 20), FABLE: (8, 40)}
MAX_ROUNDS, MAX_FABLE_ROUNDS = 3, 2
# Child processes get no console window of their own (nothing pops up on screen).
NOWIN = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
# Call Codex's real entry point (the npm .cmd wrapper mangles quoted arguments).
CODEX_JS = os.path.join(os.environ.get('APPDATA', ''), 'npm', 'node_modules', '@openai', 'codex', 'bin', 'codex.js')


def log(*a):
    line = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S ') + ' '.join(str(x) for x in a)
    print(line, flush=True)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')


def rd(p):
    return pathlib.Path(p).read_text(encoding='utf-8')


def wr(p, s):
    pathlib.Path(p).write_text(s, encoding='utf-8')


def env(n):
    v = os.environ.get(n)
    if v:
        return v
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as k:
        return winreg.QueryValueEx(k, n)[0]


client = anthropic.Anthropic(api_key=env('ANTHROPIC_CREDITS_KEY'),
                             default_headers={'anthropic-workspace-id': env('ANTHROPIC_CREDITS_WORKSPACE')},
                             max_retries=5, timeout=3600)


def spent():
    return json.loads(rd(SPEND))['usd'] if SPEND.exists() else 0.0


def add_spend(x):
    wr(SPEND, json.dumps({'usd': round(spent() + x, 4)}))


def call(model, system, user, maxt, label):
    """Stream one call; continue up to 3 times if it stops at max_tokens."""
    msgs = [{'role': 'user', 'content': user}]
    n = client.messages.count_tokens(model=model, system=system, messages=msgs).input_tokens
    worst = n * PRICE[model][0] / 1e6 + maxt * PRICE[model][1] / 1e6
    log(label, model, 'input tokens', n, 'worst case $%.2f' % worst, 'spent so far $%.2f' % spent())
    if DRY:
        return None
    if spent() + worst > BUDGET:
        log('STOP: budget $%.0f would be exceeded at step' % BUDGET, label)
        sys.exit(2)
    out = ''
    for part in range(4):
        kw = dict(model=model, max_tokens=maxt, system=system, messages=msgs,
                  output_config={'effort': 'high'}, betas=['server-side-fallback-2026-07-01'])
        try:
            s = client.beta.messages.stream(fallbacks='default', **kw)
        except TypeError:
            s = client.beta.messages.stream(extra_body={'fallbacks': 'default'}, **kw)
        with s as st:
            msg = st.get_final_message()
        u = msg.usage
        cost = u.input_tokens * PRICE[model][0] / 1e6 + u.output_tokens * PRICE[model][1] / 1e6
        add_spend(cost)
        log(label, 'part', part + 1, 'served by', msg.model, 'stop', msg.stop_reason,
            'in', u.input_tokens, 'out', u.output_tokens, 'cost $%.2f' % cost, 'total $%.2f' % spent())
        if msg.stop_reason == 'refusal':
            log('STOP: refusal at', label)
            sys.exit(3)
        text = ''.join(b.text for b in msg.content if b.type == 'text')
        out += text
        if msg.stop_reason != 'max_tokens':
            return out
        msgs = msgs + [{'role': 'assistant', 'content': text},
                       {'role': 'user', 'content': 'Continue exactly where you stopped. Do not repeat anything.'}]
        if spent() + worst > BUDGET:
            log('STOP: budget reached mid-continuation at', label)
            sys.exit(2)
    return out


def verdict(text):
    if not text or not text.strip():
        return 'NO ANSWER'
    m = re.search(r'verdict[^\n]*', text, re.I) or re.search(r'(NOT HAPPY|HAPPY)', text)
    line = m.group(0).upper() if m else ''
    return 'NOT HAPPY' if 'NOT HAPPY' in line else ('HAPPY' if 'HAPPY' in line else 'UNCLEAR')


# ---------- prompts ----------
WRITE_SYS = """You are the lead designer. Write the detailed design and specification that the brief asks for in its section 8. A design, not code.
- Answer every section 8 item, in order, each as its own chapter.
- Open with the Phase 1 chapter (brief rule 18 and section 8 item 13): how speed, memory, learning and storage stay under control together, with arithmetic.
- For every section 6 target give a predicted number with the arithmetic. For every section 7 exam test say how the design passes it.
- Keep every fixed rule in section 4. Plain English, tables where they help.
- Work only from the brief. Output only the complete design in Markdown, start to end."""

CHECK_SYS = """You check a design against its brief.
First, a Markdown table of every section 8 item and section 7 exam test that the design misses, gets wrong or contradicts, and every arithmetic error, with the fix.
Then a line containing exactly =====DESIGN===== on its own.
Then the complete fixed design in Markdown, start to end. Change only what the table requires."""

REVIEW_RULES = """Judge DESIGN.md against BRIEF.md only. Answer in at most 700 words:
1. Verdict: HAPPY or NOT HAPPY (write the line as "Verdict: HAPPY" or "Verdict: NOT HAPPY").
2. For each NOT HAPPY point: the brief rule or target it breaks, and the exact replacement text.
Block ONLY on: a section 8 item missing; a target the design cannot meet, shown with arithmetic; a broken fixed rule (one system, the scoring choice, Phase 1 first). Style points are not blockers."""

CONFIRM_RULES = """You reviewed this design before and listed blockers (your earlier review is below or named). An editor has applied them.
Check ONLY your own blockers, plus any contradiction the edit created. At most 250 words:
1. "Verdict: HAPPY" or "Verdict: NOT HAPPY".
2. Each blocker: fixed yes or no.
3. If NOT HAPPY: the exact remaining replacement text. Raise nothing new."""

MERGE_SYS = """You apply reviewers' blockers to a design. Each reviewer gave exact replacement text.
1. Apply every blocker, using the reviewer's text where possible.
2. Where two reviewers change the same place differently, meet BOTH (take the stricter number, keep every condition).
3. Make each change consistent everywhere the same point appears. Change nothing else. Keep it a design, not code, in plain English.
OUTPUT: a short Markdown table (#, reviewer, blocker, where applied), then a line containing exactly =====DESIGN===== on its own, then the complete design, start to end."""

FABLE_SYS = """You are the senior reviewer. You get the brief, the design, and every review and merge log. Judge the WHOLE design, at most 900 words:
- Does it hang together as one system, and will it deliver the mission (speed, learning, memory, storage)?
- Is the Phase 1 chapter's arithmetic believable? Which predicted number is most likely to be missed, and why?
- The three biggest risks the other reviewers missed.
- "Verdict: HAPPY" or "Verdict: NOT HAPPY", with exact replacement text for each blocker.
Block ONLY on: a section 8 item missing; a target the design cannot meet, shown with arithmetic; a broken fixed rule (one system, the scoring choice, Phase 1 first)."""

FINAL_SYS = """Write FINAL.md for the owner, under 500 words, plain words, no jargon, no code names.
- First line: "Ready to build" or "Not ready", and why in one sentence.
- The design in five sentences: the language(s), how one system works, how the four numbers stay under control.
- A table of the predicted four numbers against Must and Stretch, each marked "predicted".
- The three biggest risks, and the first three build steps.
- Each reviewer's final verdict, and the total API spend (given below)."""


# ---------- reviewers ----------
def astra(prompt_file, out_name):
    out = REV / out_name
    cmd = ['node', CODEX_JS, 'exec', '--skip-git-repo-check', '-C', str(ROOT),
           '-m', 'gpt-6.2-astra', '-s', 'danger-full-access', '-c', 'model_reasoning_effort="high"',
           'You are ASTRA. Read %s and follow it exactly. Write your answer ONLY to review/%s. '
           'No other file changes, no commits.' % (prompt_file, out_name)]
    logf = open(REV / (out_name + '.log'), 'w', encoding='utf-8')
    return subprocess.Popen(cmd, cwd=ROOT, stdout=logf, stderr=subprocess.STDOUT, creationflags=NOWIN), out


def neon(bundle_text, out_name):
    bundle = REV / ('neon-bundle-' + out_name)
    wr(bundle, bundle_text)
    out = REV / out_name
    agy = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'agy', 'bin', 'agy.exe')
    cmd = [agy, '-p', 'You are NEON. Read ONLY the file review/%s in this workspace and follow the instructions '
           'at its top. Never list directories or run commands. Reply with your answer only, in Markdown.'
           % bundle.name, '--model', 'gemini-4-neon-xhigh', '--output-format', 'text']
    e = dict(os.environ, AGY_CLI_DISABLE_AUTO_UPDATE='true')
    return subprocess.Popen(cmd, cwd=ROOT, env=e, stdout=open(out, 'w', encoding='utf-8'),
                            stderr=open(REV / (out_name + '.err'), 'w', encoding='utf-8'), creationflags=NOWIN), out


def wait_all(jobs, limit=3600):
    t0 = time.time()
    for p, _ in jobs:
        try:
            p.wait(timeout=max(60, limit - (time.time() - t0)))
        except subprocess.TimeoutExpired:
            p.kill()
            log('reviewer timed out and was stopped:', p.args[0])
    return [rd(o) if o.exists() else '' for _, o in jobs]


def files_block(names):
    s = ''
    for n in names:
        s += '\n\n===== FILE %s =====\n' % n + rd(ROOT / n)
    return s


def run_reviews(tag, astra_prompt_text, neon_prompt_text, extra_files, who=('ASTRA', 'NEON')):
    """Run the named reviewers in parallel, one retry each on no answer. Returns {name: text}."""
    res = {}
    for attempt in (1, 2):
        todo = [w for w in who if verdict(res.get(w, '')) in ('NO ANSWER',)]
        if not todo:
            break
        jobs, names = [], []
        if 'ASTRA' in todo:
            pf = 'review/PROMPT-%s-astra.md' % tag
            wr(ROOT / pf, astra_prompt_text)
            jobs.append(astra(pf, 'ASTRA-%s.md' % tag)); names.append('ASTRA')
        if 'NEON' in todo:
            jobs.append(neon(neon_prompt_text + files_block(extra_files), 'NEON-%s.md' % tag)); names.append('NEON')
        log('reviews', tag, 'attempt', attempt, 'running:', ', '.join(names))
        for n, t in zip(names, wait_all(jobs)):
            res[n] = t
            log('  ', n, tag, '->', verdict(t))
    return res


def split_design(txt, label):
    if '=====DESIGN=====' not in txt:
        wr(REV / ('%s-raw.md' % label), txt)
        log('STOP: no =====DESIGN===== marker in', label, '(raw saved)')
        sys.exit(4)
    a, b = txt.split('=====DESIGN=====', 1)
    return a.strip() + '\n', b.strip() + '\n'


def merge(tag, reviews):
    user = '<BRIEF.md>' + rd(ROOT / 'BRIEF.md') + '</BRIEF.md>\n\n<DESIGN.md>' + rd(ROOT / 'DESIGN.md') + '</DESIGN.md>'
    for n, t in reviews.items():
        user += '\n\n<review reviewer="%s">%s</review>' % (n, t)
    txt = call(OPUS, MERGE_SYS, user, 128000, 'merge-' + tag)
    mlog, design = split_design(txt, 'merge-' + tag)
    wr(REV / ('MERGE-LOG-%s.md' % tag), mlog)
    wr(REV / ('DESIGN-before-%s.md' % tag), rd(ROOT / 'DESIGN.md'))
    wr(ROOT / 'DESIGN.md', design)


def keep_awake():
    """Stop Windows idle-sleeping while this process runs (released when it exits)."""
    try:
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)  # CONTINUOUS | SYSTEM_REQUIRED
    except Exception as e:
        log('keep-awake not set:', e)


def main():
    keep_awake()
    log('=== run start', 'DRY' if DRY else '', 'budget $%.0f' % BUDGET, 'spent $%.2f' % spent())
    brief = rd(ROOT / 'BRIEF.md')

    if DRY:
        call(OPUS, WRITE_SYS, '<BRIEF.md>' + brief + '</BRIEF.md>', 128000, 'write')
        call(FABLE, FABLE_SYS, brief * 5, 16000, 'fable (rough size check, 5x brief)')
        log('codex.js exists:', os.path.exists(CODEX_JS), 'node:', shutil.which('node'))
        r = subprocess.run(['node', CODEX_JS, '--version'], capture_output=True, text=True)
        log('codex version:', (r.stdout or r.stderr).strip()[:80])
        log('agy:', os.path.exists(os.path.join(os.environ.get('LOCALAPPDATA', ''), 'agy', 'bin', 'agy.exe')))
        return

    # 1. write
    if not (ROOT / 'DESIGN.md').exists():
        d = call(OPUS, WRITE_SYS, '<BRIEF.md>' + brief + '</BRIEF.md>', 128000, 'write')
        wr(REV / 'DESIGN-v1.md', d)
        wr(ROOT / 'DESIGN.md', d)
    # 2. self-check
    if not (REV / 'CHECK.md').exists():
        txt = call(OPUS, CHECK_SYS, '<BRIEF.md>' + brief + '</BRIEF.md>\n\n<DESIGN.md>' + rd(ROOT / 'DESIGN.md') + '</DESIGN.md>',
                   128000, 'self-check')
        chk, design = split_design(txt, 'self-check')
        wr(REV / 'CHECK.md', chk)
        wr(ROOT / 'DESIGN.md', design)

    # 3-4. Astra + Neon until both HAPPY
    state = json.loads(rd(REV / 'state.json')) if (REV / 'state.json').exists() else {}
    if not state.get('an_done'):
        rv = run_reviews('r1', REVIEW_RULES + '\nFiles: BRIEF.md and DESIGN.md in this folder.',
                         'INSTRUCTIONS:\n' + REVIEW_RULES + '\nThe files follow.', ['BRIEF.md', 'DESIGN.md'])
        rounds = 1
        while any(verdict(t) == 'NOT HAPPY' for t in rv.values()) and rounds <= MAX_ROUNDS:
            unhappy = {n: t for n, t in rv.items() if verdict(t) == 'NOT HAPPY'}
            merge('r%d' % rounds, unhappy)
            rounds += 1
            tag = 'c%d' % rounds
            new = run_reviews(tag,
                              CONFIRM_RULES + '\nYour earlier review: review/%s-%s.md (latest of yours). Files: BRIEF.md, DESIGN.md, review/MERGE-LOG-r%d.md.'
                              % ('ASTRA', 'r1' if rounds == 2 else 'c%d' % (rounds - 1), rounds - 1),
                              'INSTRUCTIONS:\n' + CONFIRM_RULES + '\nYour earlier review:\n' + unhappy.get('NEON', '(none)') + '\nThe files follow.',
                              ['BRIEF.md', 'DESIGN.md', 'review/MERGE-LOG-r%d.md' % (rounds - 1)],
                              who=tuple(unhappy))
            rv.update(new)
        state['an_done'] = True
        state['an_verdicts'] = {n: verdict(t) for n, t in rv.items()}
        wr(REV / 'state.json', json.dumps(state))
        log('Astra/Neon final:', state['an_verdicts'])

    # 5. Fable overview
    def everything():
        s = '<BRIEF.md>' + brief + '</BRIEF.md>\n\n<DESIGN.md>' + rd(ROOT / 'DESIGN.md') + '</DESIGN.md>'
        for f in sorted(REV.glob('*.md')):
            if f.name.startswith(('ASTRA', 'NEON', 'MERGE-LOG', 'CHECK', 'FABLE')):
                s += '\n\n<file name="review/%s">%s</file>' % (f.name, rd(f))
        return s
    if not state.get('fable_done'):
        for k in range(1, MAX_FABLE_ROUNDS + 2):
            fb = call(FABLE, FABLE_SYS, everything(), 32000, 'fable-overview-%d' % k)
            wr(REV / ('FABLE-%d.md' % k), fb)
            v = verdict(fb)
            log('Fable overview', k, '->', v)
            state['fable_verdict'] = v
            if v != 'NOT HAPPY' or k > MAX_FABLE_ROUNDS:
                break
            merge('f%d' % k, {'FABLE': fb})
            chk = run_reviews('f%d' % k,
                              'You reviewed DESIGN.md before. A senior reviewer\'s changes were applied (review/MERGE-LOG-f%d.md). '
                              'Check ONLY that the change broke none of your earlier points. "Verdict: HAPPY" or "Verdict: NOT HAPPY" '
                              'plus exact replacement text, at most 200 words. Files: BRIEF.md, DESIGN.md.' % k,
                              'INSTRUCTIONS: A senior reviewer\'s changes were applied to the design (merge log below). Check ONLY that '
                              'the change broke none of your earlier points. "Verdict: HAPPY" or "Verdict: NOT HAPPY" plus exact '
                              'replacement text, at most 200 words. The files follow.',
                              ['BRIEF.md', 'DESIGN.md', 'review/MERGE-LOG-f%d.md' % k])
            state['an_after_fable'] = {n: verdict(t) for n, t in chk.items()}
            log('Astra/Neon after Fable round', k, state['an_after_fable'])
        state['fable_done'] = True
        wr(REV / 'state.json', json.dumps(state))

    # 6. Fable final answer
    if not (ROOT / 'FINAL.md').exists():
        info = '\n\nReviewer verdicts: %s. Astra/Neon after Fable: %s. Total API spend so far: $%.2f.' % (
            json.dumps(state.get('an_verdicts')), json.dumps(state.get('an_after_fable', 'not needed')), spent())
        fin = call(FABLE, FINAL_SYS + info, '<BRIEF.md>' + brief + '</BRIEF.md>\n\n<DESIGN.md>' + rd(ROOT / 'DESIGN.md') + '</DESIGN.md>'
                   + '\n\n<FABLE-review>' + rd(sorted(REV.glob('FABLE-*.md'))[-1]) + '</FABLE-review>', 16000, 'final')
        wr(ROOT / 'FINAL.md', fin.strip() + '\n\n(Total API spend: $%.2f)\n' % spent())

    # 7. tracker + commit + push
    t = rd(ROOT / 'TRACKER.md')
    t = t.replace('| not started |', '| done: see FINAL.md, review/run.log |', 1)
    wr(ROOT / 'TRACKER.md', t)
    paths = ['DESIGN.md', 'FINAL.md', 'TRACKER.md', 'review', 'tools/run_design.py']
    subprocess.run(['git', 'add', '--'] + paths, cwd=ROOT, creationflags=NOWIN)
    subprocess.run(['git', 'commit', '-q', '-m', 'Design delivered by the unattended run (Opus, Astra, Neon, Fable); spend $%.2f' % spent(),
                    '--'] + paths, cwd=ROOT, creationflags=NOWIN)
    subprocess.run(['git', 'push', '-q'], cwd=ROOT, creationflags=NOWIN)
    log('=== run done. Spend $%.2f. FINAL.md written.' % spent())


if __name__ == '__main__':
    main()
