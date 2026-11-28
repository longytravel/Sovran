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

    const fs = require('fs');
    const os = require('os');
    const GB = 2 ** 30;
    const freeRam = os.freemem() / GB;
    const st = fs.statfsSync(dir);
    const freeDisk = (st.bavail * st.bsize) / GB;
    if (freeRam < 4) {
      problems.push('Free memory is ' + freeRam.toFixed(1) + ' GB (floor 4 GB). Stop finished helpers and ' +
        'background jobs, then say which processes hold the most memory.');
    }
    if (freeDisk < 50) {
      problems.push('Free disk is ' + freeDisk.toFixed(0) + ' GB (floor 50 GB). Delete scratch copies and ' +
        'build folders this work made, after checking nothing running uses them.');
    }
    const tracker = fs.readFileSync(require('path').join(dir, 'TRACKER.md'), 'utf8');
    const lines = tracker.replace(/\s+$/, '').split('\n').length;
    if (lines > 40) {
      problems.push('TRACKER.md is ' + lines + ' lines (max 40). Move later work to BACKLOG.md and drop old "Last done" rows.');
    }
    const rows = (name) => {
      const m = tracker.match(new RegExp('^## ' + name + '[^\\n]*\\n([\\s\\S]*?)(?=^## |$(?![\\s\\S]))', 'm'));
      return m ? m[1].split('\n').filter((l) => l.startsWith('|')).length - 2 : 0;
    };
    if (rows('Doing now') > 5) problems.push('"Doing now" has ' + rows('Doing now') + ' rows (max 5). Move the rest to BACKLOG.md.');
    if (rows('Last done') > 3) problems.push('"Last done" has ' + rows('Last done') + ' rows (max 3). Drop the oldest.');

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
