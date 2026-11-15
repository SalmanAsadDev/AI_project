// SessionStart hook: puts the running summary (session-summary.md) AND the newest part of
// claude-code-session-log.md into every new Claude session in this project, so nobody has to
// say "read the md files". Warns if the summary looks out of date.
// The project folder is found from this file's own location (<project>/.claude/hooks/).
// Never throws and never blocks the session.

import { readFileSync, statSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const DIR = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..')
const SUMMARY = join(DIR, 'session-summary.md')
const LOG = join(DIR, 'claude-code-session-log.md')
const MAX_LOG_CHARS = 12000
const MAX_SUMMARY_CHARS = 9000

function read(path, max, fromEnd) {
  try {
    let t = readFileSync(path, 'utf8')
    if (t.length > max) t = fromEnd ? t.slice(-max) : t.slice(0, max)
    return t
  } catch {
    return ''
  }
}

// If the log was written 24+ hours after the summary was last saved, the summary was missed.
function staleWarning() {
  try {
    const gapMs = statSync(LOG).mtimeMs - statSync(SUMMARY).mtimeMs
    if (gapMs > 24 * 3600 * 1000) {
      const days = Math.floor(gapMs / (24 * 3600 * 1000))
      return (
        `WARNING: session-summary.md looks OUT OF DATE (the log is about ${days} day(s) newer than the summary). ` +
        'BEFORE doing anything else: read the newer entries of claude-code-session-log.md, update session-summary.md ' +
        '(replace old facts, keep it short, no secrets), then tell the user in one line that you refreshed it.\n\n'
      )
    }
  } catch {}
  return ''
}

try {
  const summary = read(SUMMARY, MAX_SUMMARY_CHARS, false)
  let log = read(LOG, MAX_LOG_CHARS, true)
  const i = log.indexOf('\n**Ibrahim')
  if (i > 0) log = log.slice(i + 1)

  const context =
    staleWarning() +
    'AUTO-LOADED CONTEXT (SessionStart hook; the user does not need to say "read the md files").\n' +
    'PART 1 is the running summary (session-summary.md): the key facts and decisions. ' +
    'PART 2 is the NEWEST entries of claude-code-session-log.md (the full file is in the project folder). ' +
    'Treat both as already discussed and done. Keep appending every new exchange to claude-code-session-log.md ' +
    'and keep session-summary.md current, as CLAUDE.md says.\n\n' +
    '===== PART 1: session-summary.md =====\n' + summary + '\n\n' +
    '===== PART 2: newest entries of claude-code-session-log.md =====\n' + log

  process.stdout.write(
    JSON.stringify({ hookSpecificOutput: { hookEventName: 'SessionStart', additionalContext: context } }),
  )
} catch {}
process.exit(0)
