"""Research round: the team decides the chooser from the checked research.

Opus 5.5 high decides the learning chapter from research/ (reports + fact-checks + ranking), also applying
the last agreed wording fixes; Astra 6.2 high + Neon max check every choice against the fact-checks
(up to 2 fix rounds); Fable 5.2 high gives a verdict and rewrites FINAL.md. Own $15 cap.

    .venv\\Scripts\\python.exe -I tools\\research_round.py [--dry]
"""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import run_design as rd

ROOT, REV, RES = rd.ROOT, rd.REV, rd.ROOT / 'research'
START = rd.spent()
rd.BUDGET = START + 15.0
rd.DRY = '--dry' in sys.argv

DECIDE_SYS = """You are the lead designer. The team now has checked research on how the chooser (the part that picks the next tests) should work, and two small agreed wording fixes from reviewers.
Your job: decide the chooser and update the design.
1. Use ONLY research claims the fact-checks mark SUPPORTED or PARTLY. Name the claim behind each choice.
2. Prefer off-the-shelf, mature pieces where the evidence supports them; build only what does not exist. Say for each piece: off-the-shelf (which library, version and maturity) or ours (and why).
3. Where the evidence cannot settle a choice (for example the fixed card against the off-the-shelf parzen preset, or discounted Thompson sampling against TS-UCB), do not guess: add a pre-registered head-to-head test to Phase 1 BEFORE the chooser is frozen. Fix the landscape, seeds, matched random baseline, measures (best score, share of planted answers found per 500-round block, cost per pick at 10^4, 10^6, 10^7 tests, memory), the statistical test and the pass line, and the rule that picks the winner.
4. Keep every fixed rule and every target. Keep the chooser flat as history grows. Update the learning chapter, the build plan, the predicted numbers and the risks to match. Apply the two wording fixes given. Change nothing else.
OUTPUT: first a Markdown decision table (choice | off-the-shelf or ours | supporting claim and grade | how the test can overturn it), then a line containing exactly =====DESIGN===== on its own, then the complete design, start to end."""

TEAM_REVIEW = """Judge the CHOOSER DECISION in DESIGN.md (the learning chapter, the Phase 1 build plan) and the decision table in review/CHOOSER-DECISION.md, against BRIEF.md and the research in research/CHOOSER-OPTIONS.md and research/check-*.md. At most 600 words:
1. "Verdict: HAPPY" or "Verdict: NOT HAPPY".
2. Block ONLY on: a choice resting on a claim the fact-checks mark NOT SUPPORTED or that is absent from them; an unsettled choice with no pre-registered head-to-head test and winner rule; a chooser whose cost or memory per pick grows with history; a broken fixed rule or target.
3. For each blocker, the exact replacement text."""

CONFIRM = """You reviewed the chooser decision before and listed blockers. They have been applied (see review/MERGE-LOG-research-%d.md). Check ONLY your own blockers, plus any contradiction the edit created. At most 250 words: "Verdict: HAPPY" or "Verdict: NOT HAPPY"; each blocker fixed yes or no; exact remaining text if NOT HAPPY."""


def research_bundle():
    s = ''
    for p in [RES / 'CHOOSER-OPTIONS.md'] + sorted(RES.glob('check-*.md')) + sorted(RES.glob('report-*.md')):
        s += '\n\n<file name="research/%s">%s</file>' % (p.name, rd.rd(p))
    return s


def main():
    rd.keep_awake()
    rd.log('=== research round start', 'DRY' if rd.DRY else '', 'stage cap $15, spent before $%.2f' % START)
    brief = rd.rd(ROOT / 'BRIEF.md')
    fixes = '\n\n<wording_fix from="ASTRA">' + rd.rd(REV / 'ASTRA-c4.md') + '</wording_fix>' + \
            '\n\n<wording_fix from="FABLE">' + rd.rd(sorted(REV.glob('FABLE-*.md'))[-1]) + '</wording_fix>'
    user = '<BRIEF.md>' + brief + '</BRIEF.md>\n\n<DESIGN.md>' + rd.rd(ROOT / 'DESIGN.md') + '</DESIGN.md>' + \
        research_bundle() + fixes
    if rd.DRY:
        rd.call(rd.OPUS, DECIDE_SYS, user, 128000, 'decide')
        return
    state = json.loads(rd.rd(REV / 'state.json'))
    if not (REV / 'CHOOSER-DECISION.md').exists():
        rd.wr(REV / 'DESIGN-before-research.md', rd.rd(ROOT / 'DESIGN.md'))
        rd.wr(REV / 'FINAL-v1.md', rd.rd(ROOT / 'FINAL.md'))
        txt = rd.call(rd.OPUS, DECIDE_SYS, user, 128000, 'decide')
        dec, design = rd.split_design(txt, 'decide')
        rd.wr(REV / 'CHOOSER-DECISION.md', dec)
        rd.wr(ROOT / 'DESIGN.md', design)

    files = ['BRIEF.md', 'DESIGN.md', 'review/CHOOSER-DECISION.md', 'research/CHOOSER-OPTIONS.md'] + \
        ['research/' + p.name for p in sorted(RES.glob('check-*.md'))]
    rv = rd.run_reviews('research', TEAM_REVIEW, 'INSTRUCTIONS:\n' + TEAM_REVIEW + '\nThe files follow.', files)
    for k in (1, 2):
        unhappy = {n: t for n, t in rv.items() if rd.verdict(t) == 'NOT HAPPY'}
        if not unhappy:
            break
        rd.merge('research-%d' % k, unhappy)
        conf = CONFIRM % k
        new = rd.run_reviews('research-c%d' % k, conf + ' Files: BRIEF.md, DESIGN.md, research/check-*.md.',
                             'INSTRUCTIONS:\n' + conf + '\nYour earlier review:\n' + unhappy.get('NEON', '(none)') + '\nThe files follow.',
                             files + ['review/MERGE-LOG-research-%d.md' % k], who=tuple(unhappy))
        rv.update(new)
    state['research_verdicts'] = {n: rd.verdict(t) for n, t in rv.items()}
    rd.wr(REV / 'state.json', json.dumps(state))
    rd.log('research round Astra/Neon:', state['research_verdicts'])

    fb = rd.call(rd.FABLE, rd.FABLE_SYS + '\nFocus on the new chooser decision and its Phase 1 test.',
                 '<BRIEF.md>' + brief + '</BRIEF.md>\n\n<DESIGN.md>' + rd.rd(ROOT / 'DESIGN.md') + '</DESIGN.md>\n\n<CHOOSER-DECISION.md>'
                 + rd.rd(REV / 'CHOOSER-DECISION.md') + '</CHOOSER-DECISION.md>' + research_bundle(), 32000, 'fable-research')
    rd.wr(REV / 'FABLE-research.md', fb)
    state['fable_research'] = rd.verdict(fb)
    rd.log('Fable on research round ->', state['fable_research'])
    info = '\n\nThis is version 2: the chooser was decided from checked research (review/CHOOSER-DECISION.md). ' \
           'Say in one line what the chooser now is and which test decides the open choice. Reviewer verdicts: design ' \
           'Astra/Neon %s; research round %s; Fable %s. Total API spend on the design so far: $%.2f.' % (
               json.dumps(state.get('an_after_fable')), json.dumps(state['research_verdicts']), state['fable_research'], rd.spent())
    fin = rd.call(rd.FABLE, rd.FINAL_SYS + info, '<DESIGN.md>' + rd.rd(ROOT / 'DESIGN.md') + '</DESIGN.md>\n\n<FABLE-review>'
                  + fb + '</FABLE-review>', 16000, 'final-v2')
    rd.wr(ROOT / 'FINAL.md', fin.strip() + '\n\n(Total API spend on the design: $%.2f)\n' % rd.spent())
    paths = ['DESIGN.md', 'FINAL.md', 'review', 'tools/research_round.py']
    rd.subprocess.run(['git', 'add', '--'] + paths, cwd=ROOT, creationflags=rd.NOWIN)
    rd.subprocess.run(['git', 'commit', '-q', '-m', 'Research round: chooser decided from checked research; Astra, Neon, Fable; spend $%.2f'
                       % (rd.spent() - START), '--'] + paths, cwd=ROOT, creationflags=rd.NOWIN)
    rd.subprocess.run(['git', 'push', '-q'], cwd=ROOT, creationflags=rd.NOWIN)
    rd.log('=== research round done, stage spend $%.2f' % (rd.spent() - START))


if __name__ == '__main__':
    main()
