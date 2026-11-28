"""Research alternatives to Optuna for Sovran's chooser, on API credits.

Five Sonnet 5.5 researchers with web search run in parallel, one angle each; Opus 5.5 then ranks the
options. Output: research/CHOOSER-OPTIONS.md (+ raw reports). Budget-capped.

    .venv\\Scripts\\python.exe -I tools\\research_chooser.py [--dry]
"""
import os, sys, json, pathlib, datetime, winreg, concurrent.futures as cf
import anthropic

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'research'
OUT.mkdir(exist_ok=True)
LOG = OUT / 'research.log'
DRY = '--dry' in sys.argv
BUDGET = 12.0
SONNET, OPUS = 'claude-sonnet-5-5', 'claude-opus-5-5'
PRICE = {SONNET: (2, 10), OPUS: (4, 20)}
SEARCH_USD = 0.01
spent = [0.0]


def log(*a):
    line = datetime.datetime.now().strftime('%H:%M:%S ') + ' '.join(str(x) for x in a)
    print(line, flush=True)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')


def env(n):
    v = os.environ.get(n)
    if v:
        return v
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as k:
        return winreg.QueryValueEx(k, n)[0]


client = anthropic.Anthropic(api_key=env('ANTHROPIC_CREDITS_KEY'),
                             default_headers={'anthropic-workspace-id': env('ANTHROPIC_CREDITS_WORKSPACE')},
                             max_retries=5, timeout=1800)

NEEDS = """THE CHOOSER WE NEED (context for every researcher):
- It picks which strategy settings to backtest next, in a forex strategy search.
- About 10,000 "ideas" (an idea = a fixed combination of entry, exit, filter parts on one pair and timeframe), each with 2-10 settings on grids; settings are conditional (some only exist for some parts). New ideas join mid-run.
- 1,000 backtests a round, 20,000+ rounds, up to 50-150 million tests in one life. Each backtest costs 10-250 ms of CPU, so the chooser must cost far less than that per pick.
- HARD RULE: the chooser's cost per pick and its memory must stay FLAT as history grows (no re-reading all past trials). Restarts must be fast.
- It must actually learn: beat matched random picking clearly, find the best settings, avoid repeats and near-copies, keep exploring.
- Scoring rule is switchable (Sharpe default; profit, R2 and others). Results must be deterministic (same seed, same picks).
- The current tool is Optuna (TPE), whose per-pick cost grows with the number of past trials.
- The new system is written in Rust, so Rust-native or easily re-implemented methods are preferred."""

ANGLES = {
    'optimisers': "General black-box / hyperparameter optimisers and how their per-pick cost and memory scale with history: CMA-ES and its variants (IPOP, BIPOP, sep-CMA), (1+lambda)-ES, differential evolution, particle swarm, Nevergrad's portfolio, SMAC, HEBO, Hyperband/BOHB/ASHA, TuRBO, Ax/BoTorch. Which handle mixed/conditional grids, and which have bounded state?",
    'quality-diversity': "Quality-diversity and evolutionary methods for searching many separate strategy ideas at once: MAP-Elites, CMA-ME, novelty search, genetic algorithms (DEAP, pymoo), island models, genetic programming as used in trading (e.g. StrategyQuant-style). How they keep many good, different results without growing cost.",
    'bandits': "Multi-armed bandit and budget-allocation methods for deciding WHICH of thousands of ideas to spend tests on: Thompson sampling, UCB variants, successive halving, racing (irace, F-race), best-arm identification, hierarchical bandits (bandit over ideas + local search within an idea). Streaming / sufficient-statistics versions with constant memory per arm.",
    'trading-tools': "What trading-strategy optimisation tools actually use and how well it works: MetaTrader 5's genetic optimiser, AmiBroker (CMA-ES, Tribes), StrategyQuant, Build Alpha, freqtrade hyperopt, QuantConnect/LEAN optimisers, NinjaTrader. Plus overfitting controls that interact with the chooser (deflated Sharpe, probability of backtest overfitting, counting trials).",
    'scaling-evidence': "Hard evidence on scaling: measured per-trial overhead of Optuna samplers (TPE, GP, CMA-ES, NSGA-II, QMC, AutoSampler) at 10^4 to 10^7 trials; known slowdowns and their causes; libraries with constant-time ask/tell; Rust crates for optimisation (cmaes, argmin, egobox, others) and their maturity.",
}

RESEARCH_SYS = """You are a research analyst. Search the web (use several searches, prefer primary sources: papers, official docs, benchmarks) and write a report of at most 1,500 words in Markdown for your assigned angle.
For each method or tool: what it is in one plain sentence; how its per-pick cost and memory grow with history (with a source); whether it handles thousands of separate ideas with conditional grid settings; evidence it learns well (with a source); Rust availability; and a verdict for OUR chooser (good fit / partial / poor) with one reason.
End with your top 3 for our needs. Cite sources as links. Say plainly when evidence is thin."""

SYNTH_SYS = """You are the chief designer. You get five research reports on alternatives to Optuna and the needs of our chooser. Write CHOOSER-OPTIONS.md for a non-technical owner, at most 1,200 words, plain English:
1. One-paragraph answer first: is there something more suitable than Optuna for us, and what.
2. A ranked table of the 6-8 strongest options: name, what it is (plain), stays flat as history grows? (yes/no/partly), handles thousands of ideas?, evidence it learns well, Rust-ready?, verdict.
3. The best COMBINATION for us (e.g. a method to pick which idea + a method to tune settings within an idea), and why.
4. How each top option compares with a simple 'fixed card per idea' design (keep the 32 best results per idea, running counts, small tweaks around the best, 10% exploration).
5. What to test first to decide, using a made-up landscape with planted good answers, against matched random picking.
Only use claims the reports support; mark anything uncertain."""


def call(model, system, user, maxt, label, tools=None):
    msgs = [{'role': 'user', 'content': user}]
    n = client.messages.count_tokens(model=model, system=system, messages=msgs, **({'tools': tools} if tools else {})).input_tokens
    log(label, model, 'input tokens', n)
    if DRY:
        return ''
    if spent[0] > BUDGET:
        log('STOP: budget reached before', label)
        return ''
    text = ''
    for turn in range(8):
        kw = dict(model=model, max_tokens=maxt, system=system, messages=msgs, output_config={'effort': 'high'})
        if tools:
            kw['tools'] = tools
        with client.messages.stream(**kw) as st:
            msg = st.get_final_message()
        u = msg.usage
        searches = getattr(getattr(u, 'server_tool_use', None), 'web_search_requests', 0) or 0
        cost = u.input_tokens * PRICE[model][0] / 1e6 + u.output_tokens * PRICE[model][1] / 1e6 + searches * SEARCH_USD
        spent[0] += cost
        log(label, 'turn', turn + 1, 'stop', msg.stop_reason, 'in', u.input_tokens, 'out', u.output_tokens,
            'searches', searches, 'cost $%.2f' % cost, 'total $%.2f' % spent[0])
        text += ''.join(b.text for b in msg.content if b.type == 'text')
        if msg.stop_reason != 'pause_turn':
            return text
        msgs = msgs + [{'role': 'assistant', 'content': msg.content}]
        if spent[0] > BUDGET:
            log('STOP: budget reached mid', label)
            return text
    return text


def research(name, angle):
    tools = [{'type': 'web_search_20260209', 'name': 'web_search', 'max_uses': 12},
             {'type': 'web_fetch_20260209', 'name': 'web_fetch', 'max_uses': 6}]
    rep = call(SONNET, RESEARCH_SYS, NEEDS + '\n\nYOUR ANGLE: ' + angle, 16000, 'research-' + name, tools)
    if rep:
        (OUT / ('report-%s.md' % name)).write_text(rep, encoding='utf-8')
    return name, rep


def main():
    log('=== research start', 'DRY' if DRY else '', 'budget $%.0f' % BUDGET)
    with cf.ThreadPoolExecutor(max_workers=5) as ex:
        reports = dict(ex.map(lambda kv: research(*kv), ANGLES.items()))
    if DRY:
        return
    user = NEEDS + ''.join('\n\n<report angle="%s">%s</report>' % (k, v) for k, v in reports.items() if v)
    final = call(OPUS, SYNTH_SYS, user, 16000, 'synthesis')
    (OUT / 'CHOOSER-OPTIONS.md').write_text(final.strip() + '\n\n(Research spend: $%.2f)\n' % spent[0], encoding='utf-8')
    log('=== research done, spend $%.2f' % spent[0])


if __name__ == '__main__':
    main()
