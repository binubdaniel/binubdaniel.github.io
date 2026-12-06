# Builder Loop v1.4: self-reflection + coaching for building with Claude

Two Claude Code skills that run entirely on your machine:

| Command | What you get | How often |
|---|---|---|
| `/builder-reflect` | Scores on 8 builder attributes, private tabbed HTML report, anonymised share card (HTML + markdown) | Every 4–6 weeks |
| `/builder-reflect session` | Same, for just the current session | After a big piece of work |
| `/builder-advisor` | Top 3 improvements with prompt templates, CLAUDE.md rules, skill drafts, 2-week plan (tabbed HTML); tracks progress | Any time |
| `/builder-advisor session` | Live coaching on the work in progress | Mid-task |

Every artifact is a self-contained HTML page that opens in any browser, no editor needed.

## Install
**Plugin (recommended):** upload `builder-loop-plugin.zip` in Claude (Customize → Plugins → Upload),
or add it to your org's plugin catalog so everyone gets it. Commands are then
`/builder-loop:builder-reflect` and `/builder-loop:builder-advisor` (the short names usually work too).

**From source (for development):** this plugin's full source lives in this repo under
`plugins/builder-loop/` (`.claude-plugin/`, `skills/`, `scripts/`). Edit it there, then run
`./plugins/builder-loop/build.sh` to rebuild `builder-loop-plugin.zip` and re-upload it.

## Share with your lead
Only the share card: `share.html` (opens in any browser), `share.md` (to paste into chat), or
`share.json` (for team roll-ups). Scores and habits, no prompt text. Read it before sending.

## Memory
Everything lives in `~/claude-builder-report/`: score history (`history.jsonl`) and dated
advice (`advice/`). Each advisor run checks which earlier habits you adopted. Delete the folder
to start fresh.

## What it reads
Claude Code transcripts on this machine (`~/.claude/projects`, or `$CLAUDE_CONFIG_DIR/projects`).
It scores **human** work only: automated sessions (e.g. `sdk-cli`) are excluded by default, and
task notifications and agent messages never count as prompts or steers. The share card reports what
was filtered. Skills are counted across personal, plugin and project scopes. Tune with
`--exclude-pattern`, `--exclude-entrypoint`, `--include-automated`, `--config-dir`.
It doesn't see claude.ai web, desktop or Cowork chats unless you pass a data export with `export=<folder>`.
