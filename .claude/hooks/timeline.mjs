// UserPromptSubmit hook: before Claude answers ANY prompt, show it the latest prompts logged in
// claude-code-session-log.md (from every session: VS Code, terminal, Slack), so "what is recent /
// what did I last send" is answered from the shared timeline. Small on purpose. Never throws.

import { readFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const LOG = join(resolve(dirname(fileURLToPath(import.meta.url)), '..', '..'), 'claude-code-session-log.md')

try {
  const lines = readFileSync(LOG, 'utf8').split('\n')
  const prompts = lines.filter((l) => l.startsWith('**Ibrahim')).slice(-5)
  const short = prompts.map((l) => (l.length > 220 ? l.slice(0, 220) + '...' : l))
  const context =
    'TIMELINE (automatic): the 5 newest prompts logged in claude-code-session-log.md, from ALL sessions ' +
    '(entries marked "via Slack" came from his phone). Newest is last. The prompt he is sending now is not logged yet. ' +
    'For questions about what is recent, read the end of the log for the full entries.\n' +
    (short.length ? short.join('\n') : '(log is empty so far)')
  process.stdout.write(
    JSON.stringify({ hookSpecificOutput: { hookEventName: 'UserPromptSubmit', additionalContext: context } }),
  )
} catch {}
process.exit(0)
