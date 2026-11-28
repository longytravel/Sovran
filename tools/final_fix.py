"""Final fix round after the research round: apply Astra's, Neon's and Fable's remaining exact text to
DESIGN.md AND review/CHOOSER-DECISION.md, then all three confirm. Uses the research round's remaining cap.

    .venv\\Scripts\\python.exe -I tools\\final_fix.py
"""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import run_design as rd

ROOT, REV = rd.ROOT, rd.REV
rd.BUDGET = 14.52 + 15.0  # same cap as the research round (design $14.52 + research round $15)

FIX_SYS = """You apply reviewers' remaining blockers. Each gave exact replacement text.
1. Apply every blocker, using the reviewer's text where possible; where two touch the same place, meet both (stricter number, every condition).
2. Keep DESIGN.md and the decision table consistent with each other everywhere.
3. Change nothing else.
OUTPUT: a short change table (#, reviewer, blocker, where applied); then a line =====DECISION=====; then the complete updated decision table file; then a line =====DESIGN=====; then the complete DESIGN.md, start to end."""

CONF = """Your earlier blockers on the chooser decision (your review is below or named) have been applied to DESIGN.md and review/CHOOSER-DECISION.md (change log: review/MERGE-LOG-final.md). Check ONLY your own blockers plus any contradiction the edit created. At most 200 words: "Verdict: HAPPY" or "Verdict: NOT HAPPY"; each blocker fixed yes or no; exact remaining text if NOT HAPPY."""


def main():
    rd.keep_awake()
    rd.log('=== final fix start, spent $%.2f, cap $%.2f' % (rd.spent(), rd.BUDGET))
    revs = {'ASTRA': rd.rd(REV / 'ASTRA-research-c2.md'), 'NEON': rd.rd(REV / 'NEON-research-c2.md'),
            'FABLE': rd.rd(REV / 'FABLE-research.md')}
    if not (REV / 'MERGE-LOG-final.md').exists():
        user = '<BRIEF.md>' + rd.rd(ROOT / 'BRIEF.md') + '</BRIEF.md>\n\n<CHOOSER-DECISION.md>' + rd.rd(REV / 'CHOOSER-DECISION.md') + \
            '</CHOOSER-DECISION.md>\n\n<DESIGN.md>' + rd.rd(ROOT / 'DESIGN.md') + '</DESIGN.md>'
        for n, t in revs.items():
            user += '\n\n<review reviewer="%s">%s</review>' % (n, t)
        txt = rd.call(rd.OPUS, FIX_SYS, user, 128000, 'final-fix')
        if '=====DECISION=====' not in txt or '=====DESIGN=====' not in txt:
            rd.wr(REV / 'final-fix-raw.md', txt); rd.log('STOP: markers missing'); sys.exit(4)
        log_, rest = txt.split('=====DECISION=====', 1)
        dec, design = rest.split('=====DESIGN=====', 1)
        rd.wr(REV / 'DESIGN-before-final-fix.md', rd.rd(ROOT / 'DESIGN.md'))
        rd.wr(REV / 'MERGE-LOG-final.md', log_.strip() + '\n')
        rd.wr(REV / 'CHOOSER-DECISION.md', dec.strip() + '\n')
        rd.wr(ROOT / 'DESIGN.md', design.strip() + '\n')
    files = ['BRIEF.md', 'DESIGN.md', 'review/CHOOSER-DECISION.md', 'review/MERGE-LOG-final.md']
    res = rd.run_reviews('final', CONF + ' Your earlier review: review/ASTRA-research-c2.md. Files: ' + ', '.join(files) + '.',
                         'INSTRUCTIONS:\n' + CONF + '\nYour earlier review:\n' + revs['NEON'] + '\nThe files follow.', files)
    fb = rd.call(rd.FABLE, CONF + '\nYour earlier review is given.', '<your_earlier_review>' + revs['FABLE'] + '</your_earlier_review>'
                 + ''.join('\n\n<file name="%s">%s</file>' % (f, rd.rd(ROOT / f)) for f in files), 16000, 'fable-final-confirm')
    rd.wr(REV / 'FABLE-final.md', fb)
    verdicts = {n: rd.verdict(t) for n, t in res.items()}
    verdicts['FABLE'] = rd.verdict(fb)
    st = json.loads(rd.rd(REV / 'state.json')); st['final_fix'] = verdicts; rd.wr(REV / 'state.json', json.dumps(st))
    rd.log('final confirm:', verdicts)
    fin = rd.rd(ROOT / 'FINAL.md')
    fin += '\n\n**Final fix round (%s):** the last reviewer text was applied to the design and the decision table. Verdicts: %s. Total API spend on the design: $%.2f.\n' % (
        'after the research round', ', '.join('%s %s' % kv for kv in verdicts.items()), rd.spent())
    rd.wr(ROOT / 'FINAL.md', fin)
    paths = ['DESIGN.md', 'FINAL.md', 'review', 'tools/final_fix.py']
    rd.subprocess.run(['git', 'add', '--'] + paths, cwd=ROOT, creationflags=rd.NOWIN)
    rd.subprocess.run(['git', 'commit', '-q', '-m', 'Final fix round: last Astra/Neon/Fable text applied; verdicts %s' % json.dumps(verdicts),
                       '--'] + paths, cwd=ROOT, creationflags=rd.NOWIN)
    rd.subprocess.run(['git', 'push', '-q'], cwd=ROOT, creationflags=rd.NOWIN)
    rd.log('=== final fix done, total $%.2f' % rd.spent())


if __name__ == '__main__':
    main()
