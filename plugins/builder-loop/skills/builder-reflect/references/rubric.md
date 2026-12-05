# AI-native Product Builder Rubric (2026–27)

In 2026–27 code is cheap. What sets a builder apart is how well they **frame the problem, steer
agents, verify the work, and ship outcomes users care about**. Each attribute scores 1–5.
Overall score = weighted average × 20 (0–100).

| ID | Attribute | Weight |
|----|-----------|--------|
| A1 | Problem framing & intent | 15% |
| A2 | Context engineering | 15% |
| A3 | Orchestration & decomposition | 12% |
| A4 | Verification & quality taste | 15% |
| A5 | Judgement & healthy scepticism | 10% |
| A6 | Outcome orientation / shipping | 13% |
| A7 | User & business centricity | 10% |
| A8 | Leverage & systematising | 10% |

---

## A1 — Problem framing & intent
Does the builder say *what* and *why* before *how*? Do they define "done"?
- Signals: first-prompt length and specificity, mentions of constraints / acceptance criteria / files, few "no, I meant…" corrections.
- **1**: one-line vague asks ("fix it", "make it better"); the goal emerges only after several corrections.
- **3**: states the goal and some constraints; "done" is usually implied.
- **5**: crisp brief: goal, constraints, non-goals, acceptance criteria, relevant files/links. Claude rarely has to guess.

## A2 — Context engineering
Do they give the model the right context, and make it last?
- Signals: CLAUDE.md files, @file references, pasted specs/errors, skills, MCP tools to pull real data, not re-explaining the same context each session.
- **1**: no project memory; repeats the same background every session or gives none.
- **3**: some CLAUDE.md / file references; context is mostly adequate.
- **5**: curated CLAUDE.md, skills, and connectors. Sessions start "warm"; context is precise, not dumped.

## A3 — Orchestration & decomposition
Do they break big work into steps and steer agents instead of one giant ask?
- Signals: plan mode, an agreed plan before coding, subagents/parallel tasks, sessions scoped to one outcome.
- **1**: one sprawling session doing everything; no plan; lots of thrash.
- **3**: sometimes plans first; splits big tasks occasionally.
- **5**: plans first by habit, delegates parallel work, sizes each session to one clear outcome.

## A4 — Verification & quality taste
Do they prove it works?
- Signals: asks for or runs tests, reviews diffs, runs the app, uses code review, rejects output that doesn't meet the bar.
- **1**: accepts output untested; bugs surface later.
- **3**: tests sometimes; checks the happy path.
- **5**: verification is built into every ask (tests, evals, screenshots, review). Clear quality bar, enforced.

## A5 — Judgement & healthy scepticism
Do they think *with* Claude, not just accept?
- Signals: challenges assumptions, asks "why / what are the trade-offs", catches wrong answers, asks for alternatives before big decisions, owns the final decision.
- **1**: accepts everything; or argues without reasons.
- **3**: catches obvious errors; occasionally asks for trade-offs.
- **5**: interrogates trade-offs, asks Claude to critique its own plan, makes reasoned calls and records why.

## A6 — Outcome orientation / shipping
Do sessions end in something real?
- Signals: commits, PRs, docs, decisions per session; few abandoned or looping sessions; interruptions used to redirect rather than out of frustration.
- **1**: most sessions fizzle or loop on the same bug.
- **3**: about half end in a shippable artefact.
- **5**: most sessions end in a merged-quality PR, decision, or deliverable. Small, frequent shipments.

## A7 — User & business centricity
Do they build for a user and a metric, not just for the code?
- Signals: mentions users/customers/personas, UX, edge cases real people hit, metrics/KPIs, acceptance criteria phrased as user value; uses Claude for research and discovery, not only implementation.
- **1**: purely technical asks with no "who is this for".
- **3**: occasional user framing.
- **5**: every meaningful build ties back to a user problem and a measurable outcome; Claude is used for discovery, specs, and validation too.

## A8 — Leverage & systematising
Do they turn repeated work into reusable assets?
- Signals: creates or uses skills, slash commands, hooks, templates; repeated instructions get codified; shares assets with the team; work spans code, docs, data, and design.
- **1**: retypes the same instructions; Claude is only a chat box.
- **3**: uses a few team skills/commands.
- **5**: builds and shares skills, hooks and automations; the team gets faster because of them.

---

## Role lens (same attributes, different evidence)

| Attribute | Engineer | PM / BA | Designer |
|---|---|---|---|
| A4 Verification | tests, review, running the app | checking claims against data, sources and user evidence | checking against heuristics, accessibility, real content |
| A6 Shipping | commits, PRs | specs, PRDs, decisions, tickets, stakeholder docs | prototypes, flows, design specs |
| A3 Orchestration | plan mode, subagents | breaking discovery into research → synthesis → spec | exploring several options before converging |

Without commit/PR data, judge A6 from the deliverables the transcripts show.

## Calibration anchors (so repeated runs agree)

Use these as **caps** unless the transcripts clearly show otherwise:
- A1 ≤ 2 if average corrections per session > 1.5, or fewer than 30% of first prompts state criteria.
- A3 ≤ 2 if plan mode and subagents each appear in fewer than 10% of build sessions.
- A4 ≤ 2 if tests (or the role-equivalent check) appear in fewer than 20% of sessions that changed things.
- A6 ≤ 2 if fewer than 30% of sessions have a shipped signal or a clear deliverable.
- A8 ≤ 2 if no skills, slash commands or CLAUDE.md are in use.
- Award a 5 only with at least 2 independent pieces of strong evidence.

## Archetypes (pick the best fit)
- **Architect-Orchestrator**: high A1, A3, A4. Plans, delegates, verifies.
- **Fast Shipper**: high A6, lower A4/A5. Ships a lot; quality risk.
- **Explorer**: high A5, A7, lower A6. Great questions; fewer finished outcomes.
- **Toolsmith**: high A2, A8. Builds leverage for everyone.
- **Pair-Programmer**: mid everywhere, low A3/A8. Uses Claude as autocomplete-plus; big upside in delegating.
- **Emerging**: mostly 1–2. Early in the journey; focus on A1 and A4 first.
