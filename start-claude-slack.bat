@echo off
rem Starts a NEW Claude session connected to Slack (Claude Bridge AIProjet).
cd /d "C:\Users\Ibrahim\Desktop\AI_projet"
set CLAUDE_SLACK_BRIDGE=1
set CLAUDE_SLACK_PROJECT=AIProjet
claude --dangerously-load-development-channels server:slack-bridge
