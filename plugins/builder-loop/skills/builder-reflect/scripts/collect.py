#!/usr/bin/env python3
"""Local-only digest of Claude Code transcripts for builder-reflect. Sends nothing anywhere."""
import argparse, json, os, re, glob
from collections import Counter
from datetime import datetime, timedelta, timezone

CORRECTION = re.compile(r"^\W*(no\b|nope|wrong|that'?s not|not what|i meant|actually|revert|undo|still (broken|failing|not)|doesn'?t work|didn'?t work|try again|you (broke|missed|forgot))", re.I)
CRITERIA = re.compile(r"\b(must|should|acceptance|done when|definition of done|constraint|don'?t|avoid|expected|edge case|test)\b", re.I)
USERISH = re.compile(r"\b(users?|customers?|clients?|persona|ux|conversion|retention|churn|kpi|metric|onboarding|journey|feedback|pain ?point)\b", re.I)
WHY = re.compile(r"\b(why|trade-?offs?|pros and cons|alternatives?|what are the risks|critique|review (your|the) plan)\b", re.I)
TESTCMD = re.compile(r"^(\S+=\S+\s+)*(npx\s+|uv run\s+|poetry run\s+|python3? -m\s+)?(pytest|jest|vitest|mocha|go test|cargo test|(npm|pnpm|yarn|bun)( run)? (test|e2e)|playwright test|rspec|phpunit|tox|unittest|make test)\b")
SEG = re.compile(r"&&|\|\||;|\n|\|")

def segments(cmd):
    # drop heredoc bodies so file text written by the command isn't counted
    cmd = re.sub(r"<<-?\s*'?(\w+)'?.*?\n\1\b", "", cmd, flags=re.S)
    return [x.strip().lstrip("(") for x in SEG.split(cmd) if x.strip()]
FILEREF = re.compile(r"(@[\w./-]+|\b[\w-]+/[\w./-]+\.\w{1,5}\b|\b\w+\.(py|ts|tsx|js|go|rs|java|md|sql|yaml|yml|json)\b)")

SECRET = re.compile(r"(sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|xox[abpr]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16}|eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+|(?i:(password|passwd|secret|token|api[_-]?key)\s*[:=]\s*)\S+)")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
COMPACT = "This session is being continued from a previous conversation"

def redact(t):
    return EMAIL.sub("<email>", SECRET.sub("<redacted>", t))

def parse_ts(s):
    try: return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception: return None

def text_of(content):
    if isinstance(content, str): return content, False
    parts, is_tool_result = [], False
    for b in content or []:
        if isinstance(b, dict):
            if b.get("type") == "text": parts.append(b.get("text", ""))
            elif b.get("type") == "tool_result": is_tool_result = True
    return "\n".join(parts), is_tool_result

# Entrypoints that mean the whole session was driven by automation, not a person at a keyboard.
AUTOMATED_ENTRYPOINTS = {"sdk-cli"}

# Pure acknowledgements: frequent, but never worth turning into a command or a rule.
ACK_REPLIES = {"yes", "y", "ok", "okay", "k", "yep", "yeah", "no", "nope", "sure", "thanks",
               "thank you", "continue", "go", "go ahead", "proceed", "do it", "cool", "nice",
               "great", "done", "next", "go on", "please", "please do", "yes please", "perfect",
               "good", "right", "correct", "exactly", "agreed", "stop", "wait", "hmm", "yes!",
               "ok go", "keep going", "carry on"}

def norm_reply(t):
    """Normalise a short message so repeats collapse: lower-case, single-spaced, no edge punctuation."""
    t = re.sub(r"\s+", " ", t.strip().lower())
    return t.strip(" .,!?…:;\"'`-")

def config_dirs(explicit):
    """Resolve Claude config dirs: --config-dir, else $CLAUDE_CONFIG_DIR (os.pathsep-separated),
    else ~/.claude. These hold skills, plugins and CLAUDE.md."""
    if explicit:
        return [os.path.expanduser(d) for d in explicit]
    env = [p for p in os.environ.get("CLAUDE_CONFIG_DIR", "").split(os.pathsep) if p.strip()]
    return [os.path.expanduser(p) for p in env] or [os.path.expanduser("~/.claude")]

def skill_names(dirpath):
    try:
        return [d for d in os.listdir(dirpath)
                if not d.startswith(".") and os.path.isdir(os.path.join(dirpath, d))]
    except OSError:
        return []

def credit_subagent(content, sub):
    """Fold one subagent assistant turn's tool calls into `sub`, so the verification and
    shipping work a builder delegated (tests, commits, PRs, pushes, edits) is credited to the
    parent session instead of being lost. Never touches human-prompt counters."""
    for b in content or []:
        if not (isinstance(b, dict) and b.get("type") == "tool_use"):
            continue
        n = b.get("name", "?"); sub["calls"] += 1
        if n == "Bash":
            c = str((b.get("input") or {}).get("command", ""))
            for seg in segments(c):
                seg = re.sub(r"^cd \S+\s*", "", seg)
                if TESTCMD.match(seg): sub["tests"] += 1
                if seg.startswith("git commit"): sub["commits"] += 1
                if seg.startswith("gh pr create"): sub["prs"] += 1
                if seg.startswith("git push"): sub["pushes"] += 1
        elif n in ("Edit", "Write", "MultiEdit"):
            sub["edits"] += 1

def scan_subagent_files(transcript_path, sub):
    """Some Claude Code versions store subagents inline in the parent transcript (isSidechain),
    others in `<session_dir>/subagents/agent-*.jsonl` (same sessionId as the parent). Here we read
    the separate files for one parent transcript and credit their work to that session."""
    sess_dir = transcript_path[:-6] if transcript_path.endswith(".jsonl") else transcript_path
    for af in glob.glob(os.path.join(sess_dir, "subagents", "*.jsonl")):
        try:
            fh = open(af, encoding="utf-8", errors="replace")
        except OSError:
            continue
        with fh:
            for line in fh:
                try: e = json.loads(line)
                except Exception: continue
                if e.get("type") == "assistant":
                    credit_subagent((e.get("message") or {}).get("content"), sub)

def is_machine_turn(e, text):
    """True if this user-type entry is machine-originated (a task notification, a peer/agent
    message, a system-injected turn), not something the person typed. Counting these as prompts
    or steers is what inflated turns/steers on agent-heavy machines."""
    ok = (e.get("origin") or {}).get("kind")
    if ok and ok != "human":          # task-notification, peer, agent, ...
        return True
    if e.get("promptSource") == "system":
        return True
    to = e.get("turnOrigin")
    if to and to not in ("human", "user"):   # task_notification, peer, ...
        return True
    st = (text or "").lstrip()               # fallback for older transcripts without the fields
    return (st.startswith(("<task-notification", "<agent-message"))
            or st.startswith("Another Claude session sent a message:"))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--root", action="append", default=[], metavar="DIR",
                    help="transcripts root (repeatable); default: <config-dir>/projects for each config dir")
    ap.add_argument("--config-dir", action="append", default=[], metavar="DIR",
                    help="Claude config dir for skills/plugins/CLAUDE.md (repeatable); "
                         "default: $CLAUDE_CONFIG_DIR, else ~/.claude")
    ap.add_argument("--scope", choices=["all", "session"], default="all",
                    help="all = every session in the last --days (default); session = only the current/one session")
    ap.add_argument("--session-id", default=None,
                    help="with --scope session: which session (default: $CLAUDE_CODE_SESSION_ID, else the most recently active transcript)")
    ap.add_argument("--out", default=os.path.expanduser("~/claude-builder-report/digest.json"))
    ap.add_argument("--include-automated", action="store_true",
                    help="keep sessions whose entrypoint is automated (default: exclude them, e.g. sdk-cli)")
    ap.add_argument("--exclude-entrypoint", action="append", default=[], metavar="EP",
                    help="also treat this entrypoint as automated and exclude it (repeatable)")
    ap.add_argument("--exclude-pattern", default=None, metavar="REGEX",
                    help="exclude a session whose first human prompt matches this regex "
                         "(for orchestrator-spawned interactive workers)")
    a = ap.parse_args()
    since = datetime.now(timezone.utc) - timedelta(days=a.days)
    sessions, tools_total, cmds_total = [], Counter(), Counter()
    excluded = Counter()
    reply_freq = Counter(); reply_example = {}; project_cwds = set()
    auto_eps = set(a.exclude_entrypoint) | (set() if a.include_automated else AUTOMATED_ENTRYPOINTS)
    excl_re = re.compile(a.exclude_pattern, re.I) if a.exclude_pattern else None

    cfg_dirs = config_dirs(a.config_dir)
    roots = [os.path.expanduser(r) for r in a.root] or [os.path.join(c, "projects") for c in cfg_dirs]
    paths = []
    for root in roots:
        paths += [p for p in glob.glob(os.path.join(root, "**", "*.jsonl"), recursive=True)
                  if "subagents" not in p.replace("\\", "/").split("/")]
    paths = sorted(set(paths))
    if a.scope == "all":
        cutoff = since.timestamp()
        paths = [p for p in paths if os.path.getmtime(p) >= cutoff]
    if a.scope == "session":
        sid = a.session_id or os.environ.get("CLAUDE_CODE_SESSION_ID")
        match = [p for p in paths if sid and os.path.basename(p) == f"{sid}.jsonl"]
        paths = match or sorted(paths, key=os.path.getmtime)[-1:]
        since = datetime.min.replace(tzinfo=timezone.utc)
    for path in paths:
        prompts, tools, cmds = [], Counter(), Counter()
        first_ts = last_ts = None; cwd = None; entrypoint = None
        bash = Counter(); interrupts = 0; steers = 0; compactions = 0; machine_turns = 0
        sub = Counter()   # work done by subagents (sidechains), attributed to this parent session
        try:
            fh = open(path, encoding="utf-8", errors="replace")
        except OSError: continue
        with fh:
            for line in fh:
                try: e = json.loads(line)
                except Exception: continue
                ts = parse_ts(e.get("timestamp", "")) if e.get("timestamp") else None
                if ts:
                    first_ts = first_ts or ts; last_ts = ts
                cwd = cwd or e.get("cwd")
                entrypoint = entrypoint or e.get("entrypoint")
                msg = e.get("message") or {}
                att = e.get("attachment") or {}
                if e.get("isSidechain"):
                    # Inline subagent activity (some Claude Code versions). Its user turns are the
                    # parent's instructions and tool results, not the human's prompts, so they never
                    # count as prompts or steers. The real work it did is credited to this session.
                    if e.get("type") == "assistant":
                        credit_subagent(msg.get("content"), sub)
                    continue
                if e.get("type") == "attachment" and att.get("type") == "queued_command" and att.get("prompt"):
                    # Only a genuinely human queued command is a mid-turn steer. Task notifications and
                    # agent messages are also delivered as queued_command (older versions had no origin
                    # field and defaulted to "human"), which over-counted steers. Count as human when the
                    # origin says human, or humanTurn is set, or (older transcripts) it is a plain typed
                    # prompt with no non-human origin and no notification/agent-message body.
                    ok = (att.get("origin") or {}).get("kind")
                    qp = str(att["prompt"]).lstrip()
                    notif = qp.startswith(("<task-notification", "<agent-message"))
                    human_q = (ok == "human" or att.get("humanTurn") is True
                               or (ok is None and att.get("commandMode") == "prompt" and not notif))
                    if human_q:
                        prompts.append((ts, str(att["prompt"]))); steers += 1
                    continue
                if e.get("isCompactSummary"): compactions += 1; continue
                if e.get("type") == "user" and not e.get("isMeta"):
                    t, is_tr = text_of(msg.get("content"))
                    if is_tr or not t.strip(): continue
                    m = re.search(r"<command-name>/?([^<]+)</command-name>", t)
                    if m: cmds[m.group(1).strip()] += 1; continue
                    if "[Request interrupted by user" in t: interrupts += 1; continue
                    if t.lstrip().startswith(COMPACT): compactions += 1; continue
                    if t.lstrip().startswith(("<local-command", "<system-reminder", "<command-", "Caveat:")): continue
                    if is_machine_turn(e, t): machine_turns += 1; continue
                    t = re.sub(r"<system-reminder>.*?</system-reminder>", "", t, flags=re.S).strip()
                    if t: prompts.append((ts, t))
                elif e.get("type") == "assistant":
                    for b in msg.get("content") or []:
                        if isinstance(b, dict) and b.get("type") == "tool_use":
                            n = b.get("name", "?"); tools[n] += 1
                            if n == "Bash":
                                c = str((b.get("input") or {}).get("command", ""))
                                for seg in segments(c):
                                    seg = re.sub(r"^cd \S+\s*", "", seg)
                                    if TESTCMD.match(seg): bash["tests"] += 1
                                    if seg.startswith("git commit"): bash["commits"] += 1
                                    if seg.startswith("gh pr create"): bash["prs"] += 1
                                    if seg.startswith("git push"): bash["pushes"] += 1
                            if n == "Skill":
                                cmds["skill:" + str((b.get("input") or {}).get("skill", "?"))] += 1
        if not last_ts or last_ts < since: continue
        if entrypoint in auto_eps:
            excluded["entrypoint:" + str(entrypoint)] += 1; continue
        if not prompts: continue   # no human turns left (e.g. a fully automated worker): nothing to score
        texts = [p for _, p in prompts]
        first = texts[0]
        if excl_re and excl_re.search(first):
            excluded["pattern"] += 1; continue
        # Tally short, non-trivial human messages so the most-repeated asks surface as
        # automation candidates (a repeated "commit with a sensible message" -> a command).
        for t in texts:
            if len(t) <= 80 and len(t.split()) <= 12:
                nk = norm_reply(t)
                if len(nk) >= 3 and nk not in ACK_REPLIES:
                    reply_freq[nk] += 1
                    reply_example.setdefault(nk, t.strip())
        if cwd:
            project_cwds.add(cwd)
        corrections = sum(1 for t in texts[1:] if CORRECTION.search(t[:160]))
        dur = (last_ts - first_ts).total_seconds() / 60 if first_ts else 0
        # Also credit subagents stored as separate files under this session's subagents/ folder.
        scan_subagent_files(path, sub)
        # Combine the builder's own work with work they delegated to subagents.
        tests_all = bash["tests"] + sub["tests"]
        commits_all = bash["commits"] + sub["commits"]
        prs_all = bash["prs"] + sub["prs"]
        edits_all = tools["Edit"] + tools["Write"] + tools["MultiEdit"] + sub["edits"]
        shipped = commits_all > 0 or prs_all > 0 or (edits_all > 0 and tests_all > 0)
        s = {
            "transcript": path,
            "project": os.path.basename(cwd or os.path.dirname(path)),
            "entrypoint": entrypoint,
            "date": first_ts.date().isoformat() if first_ts else None,
            "duration_min": round(dur, 1),
            "user_turns": len(texts),
            "machine_turns_skipped": machine_turns,
            "corrections": corrections,
            "interrupts": interrupts,
            "mid_turn_steers": steers,
            "compactions": compactions,
            "first_prompt_words": min(len(first.split()), 400),
            "first_prompt_has_criteria": bool(CRITERIA.search(first)),
            "first_prompt_has_file_refs": bool(FILEREF.search(first)),
            "user_centric_prompts": sum(1 for t in texts if USERISH.search(t)),
            "why_tradeoff_prompts": sum(1 for t in texts if WHY.search(t)),
            "tools": dict(tools),
            "commands": dict(cmds),
            "tests_run": tests_all, "commits": commits_all, "prs": prs_all,
            "edits": edits_all,
            "plan_mode": (tools["EnterPlanMode"] + tools["ExitPlanMode"] > 0
                          or any(k == "plan" or k.startswith("skill:plan") for k in cmds)),
            "subagents": tools["Agent"] + tools["Task"],
            "subagent_contrib": {"calls": sub["calls"], "tests": sub["tests"],
                                 "commits": sub["commits"], "prs": sub["prs"], "edits": sub["edits"]},
            "shipped_signal": bool(shipped),
            "first_prompt": redact(first[:600]),
            "sample_followups": [redact(t[:300]) for t in texts[1:6]],
        }
        sessions.append(s); tools_total.update(tools); cmds_total.update(cmds)

    sessions.sort(key=lambda s: s["date"] or "")
    n = len(sessions) or 1
    def avg(k): return round(sum(s[k] for s in sessions) / n, 2)
    def pct(f): return round(100 * sum(1 for s in sessions if f(s)) / n)
    projects = sorted({s["project"] for s in sessions})
    # Skills feed A8 (leverage). Count personal, plugin and project skills across all config dirs,
    # not just ~/.claude/skills, so people who organise skills well are not undercounted.
    personal_skills, plugin_skills = set(), set()
    for c in cfg_dirs:
        personal_skills.update(skill_names(os.path.join(c, "skills")))
        for sk in glob.glob(os.path.join(c, "plugins", "**", "skills"), recursive=True):
            plugin_skills.update(skill_names(sk))
    project_skills = {(os.path.basename(cw), nm) for cw in project_cwds
                      for nm in skill_names(os.path.join(cw, ".claude", "skills"))}
    skills_total = len(personal_skills) + len(plugin_skills) + len(project_skills)
    user_claude_md = any(os.path.exists(os.path.join(c, "CLAUDE.md")) for c in cfg_dirs)
    MAX = 40
    if len(sessions) > MAX:  # keep the digest small: the most telling sessions, stats still cover all
        tell = lambda s: (s["corrections"] + s["mid_turn_steers"] + s["interrupts"], s["user_turns"], s["prs"] + s["commits"])
        keep = {id(x) for x in sorted(sessions, key=tell, reverse=True)[:30]} | {id(x) for x in sessions[-10:]}
        sampled = [x for x in sessions if id(x) in keep]
    else:
        sampled = sessions
    digest = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "scope": a.scope,
        "period_days": a.days if a.scope == "all" else None,
        "summary": {
            "sessions": len(sessions),
            "low_sample": len(sessions) < 5,
            "avg_mid_turn_steers": avg("mid_turn_steers") if sessions else 0,
            "avg_interrupts": avg("interrupts") if sessions else 0,
            "active_days": len({s["date"] for s in sessions}),
            "projects": projects,
            "avg_user_turns": avg("user_turns") if sessions else 0,
            "avg_corrections_per_session": avg("corrections") if sessions else 0,
            "avg_first_prompt_words": avg("first_prompt_words") if sessions else 0,
            "pct_first_prompt_with_criteria": pct(lambda s: s["first_prompt_has_criteria"]),
            "pct_first_prompt_with_file_refs": pct(lambda s: s["first_prompt_has_file_refs"]),
            "pct_sessions_plan_mode": pct(lambda s: s["plan_mode"]),
            "pct_sessions_with_subagents": pct(lambda s: s["subagents"] > 0),
            "pct_sessions_running_tests": pct(lambda s: s["tests_run"] > 0),
            "pct_sessions_shipped_signal": pct(lambda s: s["shipped_signal"]),
            "pct_sessions_user_centric": pct(lambda s: s["user_centric_prompts"] > 0),
            "pct_sessions_asking_why": pct(lambda s: s["why_tradeoff_prompts"] > 0),
            "total_commits": sum(s["commits"] for s in sessions),
            "total_prs": sum(s["prs"] for s in sessions),
            "top_tools": tools_total.most_common(15),
            "commands_and_skills_used": cmds_total.most_common(25),
            "user_claude_md": user_claude_md,
            "user_skills_installed": skills_total,
            "skills": {"personal": len(personal_skills), "plugin": len(plugin_skills),
                       "project": len(project_skills), "total": skills_total},
            "machine_turns_skipped": sum(s["machine_turns_skipped"] for s in sessions),
            "subagent_work": {
                "sessions_delegating": sum(1 for s in sessions if (s.get("subagent_contrib") or {}).get("calls")),
                "tool_calls": sum((s.get("subagent_contrib") or {}).get("calls", 0) for s in sessions),
                "tests": sum((s.get("subagent_contrib") or {}).get("tests", 0) for s in sessions),
                "commits": sum((s.get("subagent_contrib") or {}).get("commits", 0) for s in sessions),
                "prs": sum((s.get("subagent_contrib") or {}).get("prs", 0) for s in sessions),
                "edits": sum((s.get("subagent_contrib") or {}).get("edits", 0) for s in sessions),
            },
            "filters": {
                "window_days": a.days if a.scope == "all" else None,
                "roots": roots,
                "config_dirs": cfg_dirs,
                "excluded_entrypoints": sorted(auto_eps),
                "exclude_pattern": a.exclude_pattern,
            },
            "excluded_sessions": {"total": sum(excluded.values()), "by_reason": dict(excluded)},
            "repeated_short_replies": [{"text": redact(reply_example[k][:120]), "count": c}
                                       for k, c in reply_freq.most_common(20) if c >= 3],
        },
        "sessions_in_digest": len(sampled),
        "sessions": sampled,
    }
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w") as f: json.dump(digest, f, indent=2, default=str)
    exc = sum(excluded.values())
    exc_note = f" ({exc} excluded: {dict(excluded)})" if exc else ""
    print(f"{len(sessions)} sessions{exc_note} over {digest['summary']['active_days']} active days -> {a.out}")

if __name__ == "__main__":
    main()
