---
name: builder-advisor
description: Personal coach for building products with Claude. Turns your builder-reflect results and recent sessions into specific improvements, such as prompt templates, CLAUDE.md rules, skills to create, and a 2-week practice plan, and tracks whether last time's habits stuck. With "session", it coaches the work in progress right now (how to steer it better before you continue). Use for "/builder-advisor", "how can I improve", "coach me", "what should I do better with Claude".
---

# Builder Advisor

`/builder-reflect` **diagnoses** (scores, periodically). This skill **prescribes**: what to change
next, made concrete enough to act on today. It runs locally and never sends data anywhere.

**Everything is grounded in the person's past interactions.** Every lever cites at least 2
real sessions. Every "Instead of" is their own prompt. Every follow-up checks what they
actually did after the last advice. If there isn't enough history (fewer than 5 sessions),
say so plainly and give lighter, clearly-labelled advice rather than generic tips.

## Modes

| Invocation | Focus |
|---|---|
| `/builder-advisor` (default) | Improvement plan from all recent sessions + latest reflect scores |
| `/builder-advisor session` | Live coaching on **this** session: how to steer the current work better from here |

Shared assets live in the sibling skill: `<skills_dir>/builder-reflect/`, where `<skills_dir>` is
the parent of this skill's base directory (the plugin's `skills/` folder) (`scripts/collect.py`,
`references/rubric.md`). If that folder is missing, tell the user to install builder-reflect too, and stop.

## Step 1 — Gather

1. Read `<skills_dir>/builder-reflect/references/rubric.md` and
   `<skills_dir>/builder-reflect/references/examples.md` (the bar for "better").
2. Default mode: if `~/claude-builder-report/scores.json` is missing or more than 14 days old,
   run builder-reflect first (all mode), then continue. Read `scores.json` and `digest.json`.
   If `~/claude-builder-report/history.jsonl` has 2+ lines with `"scope": "all"` (ignore
   session-scope lines for trends), compare runs and note which
   attributes moved and whether the previous `habits_to_try` actually show up in recent sessions.
3. Session mode: run
   `python3 <skills_dir>/builder-reflect/scripts/collect.py --scope session --out ~/claude-builder-report/session-digest.json`
   and read the current conversation itself. Don't score; coach. Never overwrite
   `digest.json` / `scores.json` in this mode.
   If `scores.json` / `digest.json` / the latest `advice/advice-*.md` exist, read them too,
   so you can link what's happening now to their usual patterns ("this is the
   late-correction pattern from 6 of your last 20 sessions") and to the habit they're
   currently practising.
4. **Past advice.** If `~/claude-builder-report/advice/` has earlier `advice-*.md` files,
   read the most recent one. Collect only the sessions since that date:
   `python3 <skills_dir>/builder-reflect/scripts/collect.py --days <days since that advice> --out ~/claude-builder-report/since-advice-digest.json`
   For each earlier lever, judge from those sessions: **adopted** (the new pattern shows up
   repeatedly), **partly**, or **not yet**, with one piece of evidence each.
   - Adopted: praise it briefly and drop it from this round.
   - Partly or not yet: keep it, but make the next step smaller and easier.
   - Never repeat an earlier rewrite word for word; use a newer real prompt.
5. **Go to the source.** For the sessions you'll cite, open the full transcript (path is in
   the digest) and read the user's turns around the moment you quote. Excerpts alone can
   mislead, for example a "no" that was actually a good catch.
6. Look for real ~/.claude/CLAUDE.md, project CLAUDE.md, and installed skills, so you don't
   recommend things they already have.

## Step 2 — Pick the levers

Choose the **3 highest-leverage improvements**: weakest attributes × weight, favouring
ones fixable with a habit or an asset. Don't spread across all 8. Each lever must cite the
evidence behind it (session date/project + what happened).

## Step 3 — Make each lever concrete

For each lever, give everything that applies:
- **Why it matters**: 1–2 lines, tied to their real sessions.
- **Instead of → Try** (required, at least 2 per lever): their **real** prompt (≤300 chars,
  already redacted in the digest; also remove client/people names) next to your rewrite,
  plus a one-line **Why** naming what changed (goal, criteria, evidence, scope, verification…).
  Use this exact format:

  > **Instead of** (2026-11-18, billing session)
  > `fix the webhook thing`
  >
  > **Try**
  > `Stripe invoice.paid webhooks are failing signature checks since Tuesday (log below). Find the cause in webhooks/stripe.py, fix it, add a test with a signed fixture. Done when the test passes.`
  >
  > **Why:** states the symptom, the evidence, where to look and what "done" means (A1, A4).

  The rewrite must be something they could paste tomorrow: same task, same voice, not a
  textbook essay. Keep it under about 3× the original length. Rewrite mid-task steers and
  corrections too, not only opening prompts.
  Only if no real prompt fits, use a pair from examples.md, adapted to their role and
  marked *(illustrative)*.
- **Prompt template**: a fill-in-the-blanks opener distilled from the rewrites, e.g.
  Goal / Context / Constraints / Done when / Verify by.
- **Asset to add**: a ready-to-paste CLAUDE.md rule, or a drafted skill (name + description +
  steps) for an instruction they keep repeating, or a hook/slash command.
- **Drill**: a small practice for the next 2 weeks ("start every build session in plan mode",
  "end each session by asking Claude to list what's untested").
- **Signal of progress**: what the next `/builder-reflect` should show if it worked.

Session mode instead gives: (a) what's going well in this session, (b) an
**Instead of → Try** rewrite of their last 1–2 prompts from this session, (c) the one or two
steering moves to make *now* (the exact next prompt to send, written out), (d) what to verify before
calling it done, (e) anything worth saving as a CLAUDE.md rule or skill from this session.

## Step 4 — Write and offer

1. Write `~/claude-builder-report/advice/advice-YYYY-MM-DD.md` (keep old files; they're
   the advisor's memory) and copy it to `~/claude-builder-report/advice.md` (latest).
   Start the file with one `# Builder Advisor: YYYY-MM-DD` title line (it becomes the page
   header), then make each major section a `## ` heading, in this order: **## Since last
   time** (adopted / partly / not yet, if any earlier advice), **## Lever 1: …**, **## Lever
   2: …**, **## Lever 3: …** (each: Instead of → Try, template, asset, drill, signal of
   progress), **## 2-week plan** (week 1 / week 2 checklist), and **## Score changes vs. last
   run**. The `##` sections become tabs in the HTML, so keep each heading's leading phrase
   short and clear ("Lever 1: …" tabs as "Lever 1"). Keep every Instead of → Try as a `>`
   blockquote (each line is its own field there).
2. Render a readable, tabbed HTML copy (opens in any browser, no editor needed, same look as
   the reflect report):

   ```
   python3 <skills_dir>/builder-reflect/scripts/md2html.py \
     ~/claude-builder-report/advice.md ~/claude-builder-report/advice.html \
     --tabs --kicker "Builder Loop · Advisor" --sub "generated YYYY-MM-DD"
   ```

   Do the same for the dated copy (`advice/advice-YYYY-MM-DD.md` → `advice/advice-YYYY-MM-DD.html`).
   Session mode doesn't write to `advice/`: it writes `session-advice.md`, then renders
   `session-advice.html` the same way with `--kicker "Builder Loop · Advisor (session)"` (drop
   `--tabs` when it's short enough to read in one pass).
3. Give the user a short summary (≤12 lines) and both paths: the `.html` to open or share,
   the `.md` to paste rules and rewrites from.
4. **Offer**, don't impose: "Want me to add these CLAUDE.md rules / create the drafted
   skill now?" Only write to CLAUDE.md or ~/.claude/skills after they say yes, and show the
   exact text first.

Tone: a senior builder coaching a peer. Specific, direct, encouraging, no generic advice.
"Write clearer prompts" is banned. Show the clearer prompt.
Every piece of advice is either a before/after, a ready-to-paste asset, or a concrete drill.
If it's none of those, cut it.
