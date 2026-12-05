# Instead of this → Try this

Reference pairs that show the bar for each attribute. The advisor uses them to shape advice.
**Always prefer a rewrite of the person's own prompt.** Use these only to illustrate a point
when their transcripts have no suitable example, and label them "illustrative".

Every pair says **why** the second is better, in one line, tied to the attribute.

---

## A1 — Problem framing & intent

**Engineer**
- ❌ `fix the login bug`
- ✅ `Login fails with 500 for SSO users since yesterday's deploy (error below). Find the root cause in auth/sso.ts, fix it, and add a regression test. Don't change the session schema. Done when: SSO login works locally and the new test passes.`
- Why: goal, evidence, scope limit and a checkable "done". Claude doesn't have to guess.

**PM**
- ❌ `write a PRD for notifications`
- ✅ `Draft a 1-page PRD for in-app notifications for clinic admins who miss appointment changes (3 support tickets attached). Goal: cut missed-change tickets by 50%. Out of scope: email/SMS. Include success metric, 3 user stories, open questions. Ask me anything unclear before writing.`
- Why: names the user, the pain, a metric and non-goals, and invites clarifying questions first.

## A2 — Context engineering

- ❌ (every session) `we use FastAPI, postgres, pytest, black, and we never use ORM lazy loading...`
- ✅ Put that once in the project `CLAUDE.md`, then: `Add the /exports endpoint following the patterns in @api/reports.py.`
- Why: context written once and reused; the prompt points at a real example instead of describing it.

- ❌ `the API is returning weird data`
- ✅ `GET /orders?status=open returns closed orders. Response sample and the query log are pasted below. Relevant code: @services/orders.py.`
- Why: concrete evidence and the exact files, not a vague description.

## A3 — Orchestration & decomposition

- ❌ `build the whole billing module with Stripe, invoices, emails and the admin UI`
- ✅ `Plan first, no code yet: break billing into steps (Stripe webhooks → invoice model → emails → admin UI), with risks and the order you'd build them. I'll approve the plan, then we'll do step 1 only.`
- Why: agree the plan before any code, and keep each session to one outcome.

- ❌ Reading 12 files one by one in the main chat.
- ✅ `Use subagents in parallel to map how auth, billing and notifications each use the User model; report back a table only.`
- Why: hands off the broad search and keeps only the conclusion.

## A4 — Verification & quality taste

**Engineer**
- ❌ `looks good, thanks`
- ✅ `Before we finish: run the tests, show me the diff summary, and list anything you didn't test or any edge case you're unsure about.`
- Why: makes Claude prove it works and say what it hasn't checked.

**PM / BA**
- ❌ Pasting Claude's market-size figure straight into a deck.
- ✅ `For each number in this summary, give the source and how confident you are. Flag anything you estimated.`
- Why: the PM version of running tests. Claims are checked before anyone relies on them.

## A5 — Judgement & healthy scepticism

- ❌ `ok do that` (to a first proposal that adds a new queue service)
- ✅ `What are 2 alternatives to adding a queue here, and what does each cost us in ops and complexity? Recommend one and say what would change your mind.`
- Why: makes Claude weigh options and lets the person make the call.

- ❌ `no that's wrong, try again`
- ✅ `That breaks the existing CSV export: it relies on the column order. Keep the order and add the new field at the end.`
- Why: the correction says what's wrong and why, so the next attempt can't repeat the mistake.

## A6 — Outcome orientation / shipping

- ❌ A 3-hour session that wanders from a bug fix to a refactor to a new feature, and ends with nothing merged.
- ✅ `Let's scope this session to the bug fix only. Note the refactor ideas in TODO.md, then open a PR for the fix.`
- Why: small, finished, shippable outcomes; side quests get parked, not chased.

## A7 — User & business centricity

- ❌ `add caching to the dashboard`
- ✅ `Clinic managers wait ~8s for the dashboard every morning (from support feedback). Target: under 2s at the 95th percentile. Find the slowest queries first, then propose a fix; caching is one option.`
- Why: starts from the user's pain and a target number, not a fixed solution.

**Designer**
- ❌ `make the onboarding screen nicer`
- ✅ `New users drop off at step 2 of onboarding (40%). Give 3 layout options that cut the required fields, with a trade-off for each. It must stay accessible (WCAG AA).`
- Why: ties the design to a measured user problem and a constraint.

## A8 — Leverage & systematising

- ❌ Typing the same 6-line "review this PR for our standards: ..." instruction every week.
- ✅ Turn it into a `/review-standards` skill (or a CLAUDE.md rule) and share it with the team.
- Why: the instruction is written once, works the same for everyone, and keeps improving.

- ❌ Manually asking Claude to run lint after every edit.
- ✅ Add a hook that runs lint after every edit automatically.
- Why: something that has to happen every time shouldn't depend on remembering to ask.

## Steering mid-task (applies across A1/A5)

- ❌ Waiting until Claude finishes a long wrong path, then `no, start over`.
- ✅ Steering early, while it works: `Stop: don't touch the migration files, only the service layer.`
- Why: early, specific steering is cheap. Late "start over" throws the work away.
