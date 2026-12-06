---
name: builder-reflect
description: Private self-reflection on how you build products with Claude. Reads your local Claude Code transcripts (~/.claude/projects) for the last N days, scores you on 8 attributes of an AI-native product builder (2026–27), shows your best and worst sessions with rewritten prompts, and produces (a) a private HTML report and (b) an anonymised share card (scores + habits, no prompt text) you can send to your lead. Use when someone says "/builder-reflect", "reflect on my Claude usage", "how good am I at using Claude", or "builder score".
---

# Builder Reflect

Goal: **honest self-reflection, not surveillance.** Everything runs on this machine.
Nothing is sent anywhere. The only thing meant to leave the machine is the share card,
and only if the user chooses to send it.

## Two modes

| Invocation | What it reviews |
|---|---|
| `/builder-reflect` (default) | **All** sessions from the last 30 days: your overall builder pattern |
| `/builder-reflect session` | **Only this session**: a quick check on how you steered the work you just did |

Other optional arguments: `days=<N>` (all mode, default 30), `session_id=<id>` (review one
specific past session), `alias=<name>` (defaults to the builder's own name, see Step 3), `export=<path>` (a claude.ai
data export folder to include as extra context). Automation filtering (Step 1) adds
`--include-automated`, `--exclude-entrypoint`, and `--exclude-pattern`.

In **session** mode, score only what that one session shows. Mark any attribute it
gives no evidence for as `confidence: "low"` and say so, rather than guessing.
Keep the coaching about this specific piece of work.

## Step 1 — Collect (deterministic, local)

Run the collector from this skill's folder:

```bash
# default: all recent sessions
python3 "<skill_dir>/scripts/collect.py" --days 30 --out ~/claude-builder-report/digest.json
# "session" mode: just the current session (or add --session-id <id>)
python3 "<skill_dir>/scripts/collect.py" --scope session --out ~/claude-builder-report/session-digest.json
```

`<skill_dir>` is the folder this SKILL.md is in. That's the "base directory" shown when the
skill loads, inside the builder-loop plugin's `skills/` folder, or `~/.claude/skills/builder-reflect`
if installed as a standalone skill.

**Only human work is scored.** Sessions whose entrypoint is automated (e.g. `sdk-cli`) are
excluded by default, and task notifications and agent/subagent messages never count as prompts or
steers. This matters on agent-heavy machines, where otherwise most "sessions" and many "turns" are
automation. The digest `summary` records what was filtered: `excluded_sessions` (count + reason),
`machine_turns_skipped`, and `filters`. When any is non-zero, say so in the hand-off, so the scores
are trustworthy and reproducible. To tune it:
- `--include-automated` keeps automated-entrypoint sessions.
- `--exclude-entrypoint <ep>` (repeatable) excludes more entrypoints.
- `--exclude-pattern <regex>` excludes a session whose first human prompt matches, for
  orchestrator-spawned *interactive* workers that are not `sdk-cli`. If the user has a filter for
  these, use it here.

If it reports 0 sessions, tell the user and stop. Don't make up results.
If `summary.low_sample` is true (fewer than 5 sessions) in all mode, say so up front and
mark every attribute `confidence: "low"`.

In session mode, use `session-digest.json` / `session-scores.json` in place of
`digest.json` / `scores.json` everywhere below, so the 30-day results are never overwritten.

## Step 2 — Read the evidence

1. Read `~/claude-builder-report/digest.json` (stats + per-session samples).
   `summary.repeated_short_replies` is the short asks the user types most (with counts). The
   ones at the top are the strongest automation candidates: name the top one or two, with their
   counts, in `automation_candidates` (and reflect them in `stop_doing` / `habits_to_try` when a
   command or rule would remove the repetition). Ignore ones that are just answers to a prompt.
2. Read `references/rubric.md`. That is the scoring standard. Apply it literally.
   Also read `references/examples.md` for the before/after bar used in `prompt_rewrites`.
   `summary.skills` splits installed skills into `personal` / `plugin` / `project`. For A8
   (leverage), weight skills the user authored (project skills, and personal ones they wrote)
   above installed marketplace plugins: a long list of installed plugins is available capability,
   not evidence of systematising. `user_skills_installed` is the total across all of these.
3. Work delegated to subagents still counts as the builder's. Each session's
   `subagent_contrib` (and `summary.subagent_work`) holds the tests, commits, PRs and edits
   that ran inside subagents the builder spawned; `tests_run`, `commits`, `prs`, `edits` and
   `shipped_signal` already fold these in. Do not mark someone down on A4 (verification) or A6
   (shipping) just because the tests or commits ran in a subagent, not the main thread: delegating
   and then verifying is leverage (A8), not a gap.
4. Steering signals matter most: `mid_turn_steers` (messages sent while Claude was working),
   `interrupts`, and `corrections`. Read what those messages said. A steer that adds a
   constraint or catches a wrong direction early is good judgement (A5). Many "no, I meant"
   steers point to weak framing (A1).
5. For 5–10 sessions that look most telling (longest, most corrections, ones that shipped
   PRs, ones that were abandoned), open the raw transcript path listed in the digest and
   read the user turns, so your judgement rests on real behaviour, not only the counters.
6. If `export=` was given, skim the claude.ai conversations for range and judgement signals.

## Step 3 — Score

**Alias.** If `alias=` was not passed, set `alias` to the builder's own name, which you already
know from the machine: `git config --global user.name` (fall back to `git config user.name`, then
the OS username from `whoami`). This card is something the person chooses to send to a lead, so an
identifiable label is the right default. It stays "anonymised" in the sense that matters: it carries
no prompt text and no project names, which live only in the private report. Use `"anonymous"` only
when no name can be found, or when the user asks for it (for example a blind team comparison).

Write `~/claude-builder-report/scores.json` with exactly this shape:

```json
{
  "alias": "<builder's name; see Alias note above, not literally anonymous>",
  "role": "engineer|pm|designer|ba|qa|lead|other (ask once if unknown)",
  "period_days": 30,   // null in session mode
  "attributes": [
    {"id": "A1", "score": 3, "confidence": "high|medium|low",
     "evidence": ["short factual observation tied to a session/date"],
     "next_step": "one concrete habit for next sprint"}
  ],
  "archetype": "one of the archetypes in rubric.md",
  "archetype_profile": {
    "one_liner": "what this archetype is, in one neutral line",
    "why_you": "2-3 sentences tying the pick to THIS person's real patterns",
    "traits": ["3-5 traits you actually observed, each concrete"],
    "mental_model": "how this builder defaults to thinking about the work",
    "plays_to": ["2-4 things this style is strong at, grounded in their scores"],
    "blind_spots": ["2-4 risks of this style, matching their lowest attributes"],
    "grows_into": "the adjacent archetype they reach by fixing their lowest attributes, and the one move that gets them there"
  },
  "strengths": ["..."],
  "habits_to_try": ["exactly 3"],
  "stop_doing": "one thing",
  "best_sessions": [{"when": "YYYY-MM-DD project", "why": "..."}],
  "worst_sessions": [{"when": "YYYY-MM-DD project", "why": "..."}],
  "prompt_rewrites": [{"before": "<=300 chars of their real prompt>", "after": "improved version"}],
  "automation_candidates": ["instruction repeated N times → make it a CLAUDE.md rule / skill"]
}
```

Rules:
- All 8 attributes (A1–A8), integer scores 1–5, each backed by at least one piece of evidence.
- Score against the anchors, not against the person's own average. A 3 is solid; 5 is rare.
- If evidence is thin, score conservatively and set `confidence: "low"`. Don't guess high.
- Don't judge volume. More sessions or tokens is not better.
- `prompt_rewrites`: 3 pairs from their real prompts, in the style of examples.md (same
  task, same voice, pasteable). The private report shows these.
- `archetype_profile`: reason it from this person's own transcripts and scores. Do not paste a
  generic, could-be-anyone description of the archetype. `traits` must be things you actually saw
  them do; `blind_spots` must line up with their lowest-scoring attributes; `grows_into` names a
  real next archetype and the single highest-leverage change. Keep it free of client, project and
  people names (it stays in the private report).
- Be direct and kind, the way a good coach would be. No flattery.
- Interpret signals for the person's role (see "Role lens" in rubric.md). A PM who ships
  specs and decisions isn't penalised for having no commits.
- `strengths`, `habits_to_try`, `stop_doing`, `next_step` and `automation_candidates`
  end up in the share card, so keep them free of client names, project names,
  people's names, URLs and code. Evidence and rewrites stay in the private report only.

## Step 4 — Render

```bash
python3 "<skill_dir>/scripts/render.py" ~/claude-builder-report/digest.json ~/claude-builder-report/scores.json ~/claude-builder-report
```

This writes:
- `report.html`: private, contains prompt excerpts and rewrites. Open it for the user.
- `share.html` + `share.md` + `share.json`: anonymised share card (scores, archetype, habits).
  **No prompt text.** `share.html` opens in any browser (best for sending to a lead who has no
  markdown viewer); `share.md` is the same content for pasting into chat; `share.json` lets a
  lead combine everyone's cards into team averages.
  (Session mode writes `session-report.html`, `session-share.html`, `session-share.md` and `session-share.json`.)
- `history.jsonl`: one line per run (scores only), used by `/builder-advisor` to track progress.

## Step 5 — Hand off

Tell the user, in under 10 lines: their overall builder score, top strength, the
three habits, and the paths to the files. Suggest `/builder-advisor` to turn the
results into concrete changes. Remind them that the share card (`share.html` /
`share.md`) is the only thing meant to be shared, and that they should read it before sending.
