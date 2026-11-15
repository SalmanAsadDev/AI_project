# Claude + Slack kit: copy the HRAPK setup to another project

This kit gives another project the **exact same setup** that HRAPK has:

| Feature | What it does |
|---|---|
| Slack bridge | Ibrahim DMs a Slack bot from his phone; the message goes into the Claude session running on the laptop; answers come back to Slack. Only Ibrahim's Slack account is accepted. |
| Photos from Slack | Photos/files sent in the Slack DM are saved in `slack-bridge/inbox/` and Claude looks at them. |
| Permission relay | When Claude needs approval, Slack gets `Reply "yes abcde" or "no abcde"`. |
| Stop message | When Claude stops, Slack gets its full final message plus "Next prompts you can send". |
| Laptop mirror | Whatever Ibrahim types in ANY laptop session of the project (VS Code panel or terminal) is also posted to his Slack DM headed "Laptop session said:", and Claude's final answer follows headed "Claude replied in the laptop session". Slack-originated prompts are not repeated. Tokens are redacted. Switch off with env `CLAUDE_SLACK_MIRROR=0`. |
| Project tag | Every Slack message starts with `*[ProjectName]*`, so projects never get mixed up. |
| Session log | Every exchange (laptop and Slack) is appended to `claude-code-session-log.md`. |
| Running summary | `session-summary.md` holds the key facts; it is loaded into every new session automatically, with a warning if it is out of date. |
| Timeline | Before every answer, Claude sees the 5 newest logged prompts from ALL sessions (so "what did I last send" is always right). |
| Launchers | `start-claude-slack.bat` (new chat) and `continue-claude-slack.bat` (latest chat). |

Kit location: `C:\Users\Ibrahim\Desktop\HRAPK\claude-slack-kit\`. HRAPK itself is the working reference (`HRAPK\slack-bridge\`, `HRAPK\.claude\`).

---

## The prompt Ibrahim gives Claude in the other project

Open Claude in the other project's folder and paste (change the name):

```
Read C:\Users\Ibrahim\Desktop\HRAPK\claude-slack-kit\README.md and set up this project exactly as described.
Project name: MyProject
Do the "Claude's part" steps yourself and walk me through "Ibrahim's part" one step at a time.
```

---

## Claude's part (the Claude session in the other project does this)

**Rules for Claude while doing this:** never ask Ibrahim to paste a token into the chat; never print `slack-bridge/.env`; check tokens only with `check.mjs` (it hides them). Do not touch the HRAPK project or its Slack app.

1. **Check Node.** Run `node --version` (needs v20 or newer; the laptop has v22). If missing, stop and tell Ibrahim.
2. **Run the installer** from the project folder (replace the name; letters, numbers, `-` and `_` only):
   ```
   node C:\Users\Ibrahim\Desktop\HRAPK\claude-slack-kit\install.mjs "<this project folder>" MyProject
   ```
   It copies `slack-bridge/`, `.claude/hooks/`, merges `.claude/settings.json` and `.mcp.json` (keeps anything already there), appends the rules to `CLAUDE.md` (keeps existing text), creates the log, summary, `.env` with placeholders and both `.bat` launchers, and runs `npm install`. Running it twice is safe.
3. **Fill in `session-summary.md`** "Project" section with what this project is (ask Ibrahim if unknown). Keep it short.
4. **Walk Ibrahim through "Ibrahim's part" below**, one step at a time, asking for a screenshot when he is unsure.
5. **Verify the tokens** after he has pasted them:
   ```
   node --env-file=slack-bridge/.env slack-bridge/check.mjs
   ```
   Expected: both tokens `ok`, `bot token works: yes`, and no `MISSING SCOPE` lines. If a scope is missing, have him add it and click **Reinstall to Workspace**, then paste the bot token again.
6. **Tell Ibrahim how to start it** (see "Start and test"). Claude cannot start the Slack session for him: it must be started from a `.bat` file in File Explorer.
7. **Log** this setup in `claude-code-session-log.md` and update `session-summary.md`.

---

## Ibrahim's part (Slack website, about 10 minutes)

Each project needs **its own Slack app** with its own two codes. Never reuse the HRAPK app ("Claude Bridge"): two projects on one app would split incoming messages and some would reach the wrong project.

1. Open **https://api.slack.com/apps**, signed in to the **ibraahim** workspace.
2. Click **Create New App** → **From a manifest** → pick **ibraahim** → **Next**.
3. Choose **JSON**, delete what is in the box, paste this (change `MyProject` in both places), **Next**, check the summary lists permissions (not "(0)"), then **Create**:
   ```json
   {
     "display_information": { "name": "Claude Bridge MyProject" },
     "features": {
       "app_home": {
         "home_tab_enabled": false,
         "messages_tab_enabled": true,
         "messages_tab_read_only_enabled": false
       },
       "bot_user": { "display_name": "Claude Bridge MyProject", "always_online": true }
     },
     "oauth_config": {
       "scopes": { "bot": ["chat:write", "im:history", "im:read", "im:write", "users:read", "files:read"] }
     },
     "settings": {
       "event_subscriptions": { "bot_events": ["message.im"] },
       "interactivity": { "is_enabled": false },
       "org_deploy_enabled": false,
       "socket_mode_enabled": true,
       "token_rotation_enabled": false
     }
   }
   ```
4. **First code (`xapp-`):** left menu **Basic Information** → scroll to **App-Level Tokens** → **Generate Token and Scopes** → name `bridge` → **Add Scope** → `connections:write` → **Generate** → **Copy**.
5. **Socket Mode:** left menu **Socket Mode** → make sure it is **On**.
6. **Second code (`xoxb-`):** left menu **Install App** → **Install to Workspace** → **Allow** → in the **OAuth Tokens** box, **Copy** the **Bot User OAuth Token**.
7. Open `slack-bridge/.env` in the new project (in VS Code). Replace `PASTE_THE_xapp_CODE_HERE` and `PASTE_THE_xoxb_CODE_HERE` with the two codes. Leave the third line. **Save.** Do not paste the codes into any chat.
8. Tell Claude "done" so it runs the check in step 5 of Claude's part.

---

## Start and test

1. Close any other Slack-connected Claude window **of this same project** (`/exit`). Windows of other projects can stay open: they use their own Slack apps.
2. In File Explorer, open the project folder and double-click **`start-claude-slack.bat`** (first time) or **`continue-claude-slack.bat`** (later). Do not double-click it inside VS Code (that only opens it as text).
3. Answer the start-up screens:
   - "New MCP server found in this project: slack-bridge" → **Use this MCP server** (not "Continue without", not "all future").
   - "Claude in Chrome extension detected" → **No, keep browser tools off**.
   - Development channels warning → **I am using this for local development**.
4. Check the start screen shows: `Channels (experimental) messages from server:slack-bridge inject directly in this session`.
5. In Slack, under **Apps**, open **Claude Bridge MyProject** and test:
   - send `hello` → an answer starting with `[MyProject]` comes back, ending with "Next prompts you can send";
   - send a photo with `what do you see?` → Claude describes it; the file appears in `slack-bridge/inbox/`;
   - type something in the laptop window → Slack gets "Laptop asked: ..." plus the answer;
   - ask `what is the most recent thing I sent?` → it answers from the log.

---

## Daily use (same as HRAPK)

- **Keep the Slack window open** (minimise, never close). Closing it stops Slack for that project.
- Laptop **on, online, sleep = Never** when plugged in (Settings → System → Power & sleep).
- **One Slack window per project at a time.** Several projects can run side by side, each with its own app and bot chat in Slack.
- `start-claude-slack.bat` = brand new chat (still gets the summary and newest log automatically). `continue-claude-slack.bat` = the most recently used chat in that folder (including one started in VS Code).
- The VS Code **chat panel** cannot connect to Slack. To work inside VS Code with Slack, open **Terminal → New Terminal** and run the `.bat` there.
- Slack shows a **summary** of the session (final messages, progress lines, questions), not every tool call. For the exact same chat on phone and laptop, Remote Control (Claude phone app, `/remote-control`) is the only true mirror.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Slack bot never answers | Is the `.bat` window open and showing the "Channels (experimental)" line? Type `/mcp`: `slack-bridge` must be connected. If it says failed, run the `check.mjs` command. |
| `check.mjs` shows a MISSING SCOPE | Slack app → **OAuth & Permissions** → **Bot Token Scopes** → add it → **Reinstall to Workspace** → copy the bot token into `.env` again → restart the `.bat`. |
| Photo says "FAILED to save" | Usually `files:read` is missing or the app was not reinstalled (see above). |
| Messages land in the wrong project | Two windows are using the same Slack app. Each project must have its own app and codes; only one window per project. |
| Slack messages never reach Claude when started another way | The bridge only runs when started by a `.bat` (it sets `CLAUDE_SLACK_BRIDGE=1`). This is on purpose: it stops VS Code sessions from opening a second Slack connection. |
| New chat doesn't know the history | Check `.claude/settings.json` has the SessionStart hook and `session-summary.md` exists. Ask "update the summary" if it is old. |

## Security

- The two codes live **only** in `slack-bridge/.env`. Never in chat, the log, the summary, CLAUDE.md, git or screenshots. If one leaks: Slack app → regenerate it → paste the new one into `.env`.
- Only Slack member `U0CHV0F4J2Y` (Ibrahim) can send messages or approve tool use; everyone else is ignored.
- Photos in `slack-bridge/inbox/` stay on the laptop; delete them when no longer needed.
- `--dangerously-load-development-channels` is needed because this is a custom channel (not on Anthropic's approved list). It is safe here because the code is our own. Channels are a research-preview feature and may change.
