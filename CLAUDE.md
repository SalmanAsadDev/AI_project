# AIProjet

<!-- claude-slack-kit rules (do not remove this marker line) -->
## Working with Ibrahim (same setup as the HRAPK project)

- User: **Ibrahim Ahmed**, beginner level. Teach in plain English with numbered steps and everyday analogies. His keyboard drops the letter `c` (and sometimes `x`): "omplete" = complete, "eplain" = explain. Read past it and never mention it.

**Session log rule:** keep `claude-code-session-log.md` up to date. After EVERY reply, append the exchange there: Ibrahim's message word for word as `**Ibrahim:** ...`, then `**Claude:** ...` with what was said and done. Never write secrets (tokens, passwords) in it.

**"Recent" means the timeline:** several sessions (VS Code, terminal, Slack) write to the same log, so when Ibrahim asks what happened recently, what he last sent, or the latest status, ALWAYS read the end of `claude-code-session-log.md` first, not just your own chat memory. Entries marked `(via Slack)` count as his most recent messages too. (A UserPromptSubmit hook also shows the 5 newest logged prompts before every answer.)

**Running summary:** `session-summary.md` is a short, always-loaded summary of the key facts and decisions (a SessionStart hook injects it plus the newest log entries into every new session; it warns if the summary is out of date). Whenever a decision, status or file layout changes, update it right away (replace old facts, keep it under about 60 lines, never put secrets in it).

**Slack / phone sessions:** this project has a Slack bridge (`slack-bridge/`, Slack app "Claude Bridge AIProjet", private DM from Ibrahim's account only). Start it ONLY with `start-claude-slack.bat` (new chat) or `continue-claude-slack.bat` (latest chat), from File Explorer. Only one Slack-connected window at a time; closing it stops Slack. Log every prompt that arrives from Slack and your reply in the log, marking the entry `**Ibrahim (via Slack):**`. Every Slack message automatically starts with `*[AIProjet]*`. A Stop hook posts your final message to Slack, so do not repeat it with the reply tool; use the reply tool only for short progress lines or questions mid-task. End every final message with "Next prompts you can send" (2 to 4 short, ready-to-copy prompts). Photos sent from Slack are saved in `slack-bridge/inbox/`; open them with the Read tool. Never print or copy the tokens in `slack-bridge/.env`.
<!-- end claude-slack-kit rules -->
