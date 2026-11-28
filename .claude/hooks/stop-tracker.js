// Stop hook: before a session ends, check (1) TRACKER.md was updated if
// files changed, and (2) the round was cleaned up: no leftover worktrees and
// no untracked scratch files. Blocks once only (stop_hook_active), and fails
// open on any error.
const { execFileSync } = require('child_process');

let input = '';
process.stdin.on('data', (c) => (input += c));
process.stdin.on('end', () => {
  try {
    const data = input ? JSON.parse(input) : {};
    if (data.stop_hook_active) return;
    const dir = process.env.CLAUDE_PROJECT_DIR || process.cwd();
    const git = (...a) => execFileSync('git', a, { cwd: dir, encoding: 'utf8' });
    const problems = [];

    const changed = git('status', '--porcelain').split('\n').filter(Boolean);
    if (changed.length && !changed.some((l) => l.trim().endsWith('TRACKER.md'))) {
      problems.push('Files changed (' + changed.length + ') but TRACKER.md was not updated: ' +
        'update "Doing now", "Done" or "Parked", and the four numbers if any were measured.');
    }
    const untracked = changed.filter((l) => l.startsWith('??')).map((l) => l.slice(3));
    if (untracked.length) {
      problems.push('Untracked files left: ' + untracked.slice(0, 8).join(', ') +
        (untracked.length > 8 ? ' ...' : '') + '. Commit what is needed, delete the rest.');
    }
    const trees = git('worktree', 'list', '--porcelain').split('\n').filter((l) => l.startsWith('worktree '));
    if (trees.length > 1) {
      problems.push('Leftover worktrees: ' + trees.slice(1).map((l) => l.slice(9)).join(', ') +
        '. Remove finished ones (git worktree remove).');
    }
    if (!problems.length) return;
    problems.push('Also stop every helper agent and background job this round started.');
    process.stdout.write(JSON.stringify({ decision: 'block', reason: 'Round clean-up check:\n- ' + problems.join('\n- ') }));
  } catch (e) {
    // fail open
  }
});
