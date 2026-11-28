// SessionStart hook: put the tracker's live sections in front of the model
// at every start, resume, clear and compaction. Fails open (never blocks).
const fs = require('fs');
const path = require('path');

try {
  const dir = process.env.CLAUDE_PROJECT_DIR || process.cwd();
  const t = fs.readFileSync(path.join(dir, 'TRACKER.md'), 'utf8');
  const pick = (name) => {
    const m = t.match(new RegExp('^## ' + name + '[^\\n]*\\n([\\s\\S]*?)(?=^## |$(?![\\s\\S]))', 'm'));
    return m ? '## ' + name + '\n' + m[1].trim() : '';
  };
  const out = [
    'SOVRAN START CHECK (from .claude/hooks/session-start.js)',
    'The rules in CLAUDE.md are binding: name the number a job moves; edge cases go to Parked;',
    'status = "solved" / "not solved yet" first, at most 5 bullets; proof = whole-round timing vs baseline.',
    '',
    (t.match(/^\*\*Phase:.*$/m) || ['Phase: see TRACKER.md'])[0],
    'Phase 1 = build only the search core and prove the four numbers; everything else waits in BACKLOG.md.',
    '',
    pick('The four numbers'),
    '',
    pick('Doing now'),
    '',
    'If the owner says "Go", do the top row of "Doing now".',
  ].join('\n');
  process.stdout.write(out + '\n');
} catch (e) {
  process.stdout.write('SOVRAN START CHECK: TRACKER.md not readable (' + e.message + '). Read CLAUDE.md and TRACKER.md first.\n');
}
