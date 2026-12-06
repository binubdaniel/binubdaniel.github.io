#!/usr/bin/env python3
"""Render builder-reflect results: private report.html + anonymised share.html / share.md (no prompt text)."""
import html, json, math, os, sys
from datetime import date
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # find theme.py even under python -I
from theme import BASE_CSS, TABS_CSS, TABS_JS, shell

ATTR = [("A1","Problem framing & intent",15),("A2","Context engineering",15),("A3","Orchestration & decomposition",12),
        ("A4","Verification & quality taste",15),("A5","Judgement & healthy scepticism",10),("A6","Outcome orientation / shipping",13),
        ("A7","User & business centricity",10),("A8","Leverage & systematising",10)]

# Report-only rules (radar, attribute cards, sessions, rewrites). Shared shell + tabs live in theme.
REPORT_CSS = """
.hero{display:flex;gap:24px;align-items:center;flex-wrap:wrap;background:var(--card);
border:1px solid var(--line);border-radius:var(--r);padding:22px;margin-top:14px}
.score{font-size:60px;font-weight:720;line-height:1;color:var(--acc);font-variant-numeric:tabular-nums}
.score small{display:block;font-size:11px;font-weight:600;color:var(--mut);letter-spacing:.12em;text-transform:uppercase;margin-top:7px}
.meta{flex:1;min-width:180px}.meta b{font-size:18px}
.arch-link{color:var(--acc);text-decoration:none;border-bottom:1px solid transparent}
.arch-link:hover{border-color:var(--acc)}
.radar{width:min(300px,100%);height:auto;flex:0 0 auto}
.ring{fill:none;stroke:var(--line)}.spoke{stroke:var(--line)}
.area{fill:var(--acc);fill-opacity:.17;stroke:var(--acc);stroke-width:2;stroke-linejoin:round}
.rdot{fill:var(--acc)}.rlab{fill:var(--mut);font-size:11px;text-anchor:middle;dominant-baseline:middle}
.attr{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:15px;margin:10px 0}
.ah{display:flex;gap:9px;align-items:baseline;flex-wrap:wrap}
.aid{font-weight:700;color:var(--mut)}.an{font-weight:600}.aw{color:var(--mut);font-size:12px}
.sc{margin-left:auto;font-weight:700;font-variant-numeric:tabular-nums}
.s1,.s2{color:var(--bad)}.s3{color:var(--mid)}.s4,.s5{color:var(--good)}
details{margin:8px 0 0}summary{cursor:pointer;color:var(--mut);font-size:13px;list-style:none}
summary::-webkit-details-marker{display:none}summary::before{content:"\\25B8  ";color:var(--mut)}
details[open] summary::before{content:"\\25BE  "}
.attr ul{margin:8px 0 0;padding-left:18px}.attr li{margin:3px 0}
.next{margin:10px 0 0;color:var(--acc);font-size:14px}.next .arrow{font-weight:700}
.legend{display:flex;gap:16px;flex-wrap:wrap;color:var(--mut);font-size:12.5px;margin:4px 0 12px}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;vertical-align:middle;margin-right:5px}
.arch-hero{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:22px;margin-top:14px}
.arch-name{font-size:26px;font-weight:680;letter-spacing:-.01em}
.arch-one{color:var(--mut);margin:8px 0 0;font-size:15px}
.arch-why{margin-top:14px;font-size:15.5px}
.arch-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin-top:12px}
.sess{border-left:3px solid var(--line);padding:3px 0 3px 14px;margin:14px 0}
.sess.good{border-color:var(--good)}.sess.bad{border-color:var(--mid)}
.sess .when{font-weight:600;font-size:13.5px}.sess .why{color:var(--mut);font-size:14px;margin-top:2px}
.rw{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:16px 0}
@media(max-width:640px){.rw{grid-template-columns:1fr}.hero{gap:14px}}
.rw .lab{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--mut)}
.rw .bad .lab{color:var(--bad)}.rw .good .lab{color:var(--good)}
"""

CSS = BASE_CSS + TABS_CSS + REPORT_CSS
JS = TABS_JS

def main():
    digest = json.load(open(sys.argv[1])); sc = json.load(open(sys.argv[2])); out = sys.argv[3]
    os.makedirs(out, exist_ok=True)
    by = {a["id"]: a for a in sc.get("attributes", [])}
    missing = [i for i, _, _ in ATTR if i not in by]
    if missing: sys.exit(f"scores.json is missing attributes: {missing}")
    overall = round(sum(by[i]["score"] * w for i, _, w in ATTR) / 100 * 20)
    S = digest["summary"]; e = html.escape
    alias = sc.get("alias", "anonymous")
    period = "this session" if digest.get("scope") == "session" else f"last {digest['period_days']} days"
    pre = "session-" if digest.get("scope") == "session" else ""

    # Coverage / filter line, so the card is honest about what was counted (important on
    # agent-heavy machines where most sessions and many turns are excluded as automated).
    flt = S.get("filters") or {}
    excluded_n = (S.get("excluded_sessions") or {}).get("total", 0)
    machine_skipped = S.get("machine_turns_skipped", 0)
    cov = [period, f"{S['sessions']} sessions scored"]
    if excluded_n:
        cov.append(f"{excluded_n} automated session{'s' if excluded_n != 1 else ''} excluded")
    if machine_skipped:
        cov.append(f"{machine_skipped} machine turns not counted")
    sw = S.get("subagent_work") or {}
    sw_bits = [f"{sw.get(k, 0)} {k}" for k in ("tests", "commits", "edits") if sw.get(k)]
    if sw_bits:
        cov.append("subagents did " + ", ".join(sw_bits) + " (credited to you)")
    coverage = " · ".join(cov)

    # ---------- share.md (anonymised: no prompt text, no project names) ----------
    lines = [f"# Builder Reflect: {alias}", "",
             f"**Overall: {overall}/100** · Archetype: **{sc.get('archetype','-')}** · {period} · Generated {date.today()}", "",
             f"_Coverage: {coverage}._", "",
             "| Attribute | Score | Confidence | Next step |", "|---|---|---|---|"]
    for i, n, _ in ATTR:
        a = by[i]; lines.append(f"| {i} {n} | {'●'*a['score']}{'○'*(5-a['score'])} {a['score']}/5 | {a.get('confidence','-')} | {a.get('next_step','')} |")
    lines += ["", "**Usage shape**", "",
              f"- {S['sessions']} sessions, {S['active_days']} active days, {len(S['projects'])} projects",
              f"- Avg turns/session {S['avg_user_turns']} · corrections/session {S['avg_corrections_per_session']}",
              f"- Mid-turn steers/session {S.get('avg_mid_turn_steers', 0)} · interrupts/session {S.get('avg_interrupts', 0)}",
              f"- Plan mode {S['pct_sessions_plan_mode']}% · subagents {S['pct_sessions_with_subagents']}% · tests run {S['pct_sessions_running_tests']}% · shipped signal {S['pct_sessions_shipped_signal']}%",
              "", "**Strengths**", ""] + [f"- {x}" for x in sc.get("strengths", [])] + \
             ["", "**Habits I'm trying next sprint**", ""] + [f"{k+1}. {x}" for k, x in enumerate(sc.get("habits_to_try", []))] + \
             ["", f"**Stop doing:** {sc.get('stop_doing','')}", "",
              "**Things I'll turn into skills / CLAUDE.md rules**", ""] + [f"- {x}" for x in sc.get("automation_candidates", [])] + \
             ["", "_Self-assessed with the builder-reflect skill. Scores are for reflection, not ranking._"]
    open(os.path.join(out, pre + "share.md"), "w").write("\n".join(lines) + "\n")

    # ---------- report.html (private, tabbed) ----------
    def esc(x): return e(str(x))
    def bar(v, mx=100): return f'<div class="bar"><span style="width:{max(2,min(100,v/mx*100)):.0f}%"></span></div>'

    def radar(pairs):
        n = len(pairs); cx, cy, R = 160, 150, 112
        def pt(i, r):
            a = -math.pi/2 + i*2*math.pi/n
            return (cx + r*math.cos(a), cy + r*math.sin(a))
        rings = "".join('<polygon class="ring" points="%s"/>' %
                        " ".join(f"{pt(i,R*lvl/5)[0]:.1f},{pt(i,R*lvl/5)[1]:.1f}" for i in range(n))
                        for lvl in (1, 2, 3, 4, 5))
        spokes = labels = ""
        for i, (aid, _) in enumerate(pairs):
            x, y = pt(i, R); spokes += f'<line class="spoke" x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}"/>'
            lx, ly = pt(i, R+14); labels += f'<text class="rlab" x="{lx:.1f}" y="{ly:.1f}">{aid}</text>'
        data = " ".join(f"{pt(i,R*s/5)[0]:.1f},{pt(i,R*s/5)[1]:.1f}" for i, (_, s) in enumerate(pairs))
        dots = "".join(f'<circle class="rdot" cx="{pt(i,R*s/5)[0]:.1f}" cy="{pt(i,R*s/5)[1]:.1f}" r="2.6"/>' for i, (_, s) in enumerate(pairs))
        return (f'<svg viewBox="0 0 320 300" class="radar" role="img" aria-label="Attribute scores radar">'
                f'{rings}{spokes}<polygon class="area" points="{data}"/>{dots}{labels}</svg>')

    def attr_card(i, n, w):
        a = by[i]; s = a["score"]; ev = a.get("evidence", [])
        lis = "".join(f"<li>{esc(x)}</li>" for x in ev)
        plural = "s" if len(ev) != 1 else ""
        return (f'<div class="attr"><div class="ah"><span class="aid">{i}</span>'
                f'<span class="an">{esc(n)}</span><span class="aw">weight {w}%</span>'
                f'<span class="sc s{s}">{s}/5</span></div>{bar(s,5)}'
                f'<details open><summary>{len(ev)} observation{plural}</summary><ul>{lis}</ul></details>'
                f'<p class="next"><span class="arrow">&rarr;</span> {esc(a.get("next_step",""))}'
                f'<span class="pill">{esc(a.get("confidence","-"))} confidence</span></p></div>')

    def ul(items): return "<ul class='plain'>" + "".join(f"<li>{esc(x)}</li>" for x in items) + "</ul>" if items else "<p><small>None.</small></p>"
    def ol(items): return "<ol>" + "".join(f"<li>{esc(x)}</li>" for x in items) + "</ol>" if items else "<p><small>None.</small></p>"
    def sess(items, cls): return "".join(f'<div class="sess {cls}"><div class="when">{esc(x.get("when",""))}</div><div class="why">{esc(x.get("why",""))}</div></div>' for x in items) or "<p><small>None recorded.</small></p>"

    stats = [("Sessions", S["sessions"]), ("Active days", S["active_days"]), ("Avg turns", S["avg_user_turns"]),
             ("Corrections / session", S["avg_corrections_per_session"]), ("First-prompt words", S["avg_first_prompt_words"]),
             ("Commits", S["total_commits"]), ("PRs", S["total_prs"]), ("Skills installed", S["user_skills_installed"])]
    pcts = [("First prompt states criteria", S["pct_first_prompt_with_criteria"]), ("First prompt references files", S["pct_first_prompt_with_file_refs"]),
            ("Plan mode", S["pct_sessions_plan_mode"]), ("Subagents", S["pct_sessions_with_subagents"]), ("Tests run", S["pct_sessions_running_tests"]),
            ("Shipped signal", S["pct_sessions_shipped_signal"]), ("User-centric framing", S["pct_sessions_user_centric"]), ("Asked why / trade-offs", S["pct_sessions_asking_why"])]
    rewrites = "".join(f'<div class="rw"><div class="bad"><div class="lab">Before</div><pre>{esc(r.get("before",""))}</pre></div>'
                       f'<div class="good"><div class="lab">After</div><pre>{esc(r.get("after",""))}</pre></div></div>'
                       for r in sc.get("prompt_rewrites", [])) or "<p><small>None.</small></p>"

    arch_name = sc.get("archetype", "-")
    ap = sc.get("archetype_profile") if isinstance(sc.get("archetype_profile"), dict) else {}
    if ap:
        arch_html = (f'<div class="arch-hero"><div class="arch-name">{esc(arch_name)}</div>'
                     f'<p class="arch-one">{esc(ap.get("one_liner",""))}</p>'
                     f'<div class="arch-why">{esc(ap.get("why_you",""))}</div></div>'
                     f'<div class="arch-grid">'
                     f'<div class="pc"><h4>Traits</h4>{ul(ap.get("traits",[]))}</div>'
                     f'<div class="pc"><h4>Plays to</h4>{ul(ap.get("plays_to",[]))}</div>'
                     f'<div class="pc"><h4>Blind spots</h4>{ul(ap.get("blind_spots",[]))}</div></div>'
                     f'<div class="pc"><h4>Mental model</h4><p>{esc(ap.get("mental_model",""))}</p></div>'
                     f'<div class="pc grow"><h4>Grows into</h4><p>{esc(ap.get("grows_into",""))}</p></div>')
        arch_one = ap.get("one_liner", "")
    else:
        arch_html = (f'<div class="arch-hero"><div class="arch-name">{esc(arch_name)}</div>'
                     f'<p class="arch-one">Run the latest <b>builder-reflect</b> to get a profile reasoned from your own sessions: traits, mental model, blind spots and the archetype you grow into.</p></div>')
        arch_one = "Your best-fit way of building with Claude."

    tabdefs = [("overview","Overview"),("attributes","Attributes"),("archetype","Archetype"),
               ("sessions","Sessions"),("rewrites","Prompt rewrites"),("automate","Automate")]
    p = []
    p.append('<!doctype html><html lang="en"><head><meta charset="utf-8">')
    p.append('<meta name="viewport" content="width=device-width,initial-scale=1">')
    p.append(f'<title>Builder Loop · {esc(alias)}</title><style>{CSS}</style></head><body>')
    p.append('<div class="wrap"><header class="top"><div class="kicker">Builder Loop · Reflect</div>')
    p.append('<h1>Your builder reflection</h1>')
    p.append(f'<div class="sub">{esc(alias)} · {esc(period)} · private report · generated {date.today()}</div></header>')
    p.append('<nav class="tabs" role="tablist">' + "".join(f'<button class="tab" role="tab" data-t="{k}">{esc(v)}</button>' for k, v in tabdefs) + '</nav>')

    # Overview
    p.append('<section class="panel" id="p-overview" role="tabpanel">')
    p.append(f'<div class="hero"><div class="score">{overall}<small>/ 100 overall</small></div>')
    p.append(f'<div class="meta"><b>Archetype: <a class="arch-link" href="#archetype">{esc(arch_name)}</a></b>')
    p.append(f'<div class="sub" style="margin-top:6px">{esc(arch_one)}</div>')
    p.append('<div class="sub" style="margin-top:8px">Overall is your 8 attributes, weighted, scaled to 100.</div></div>')
    p.append(radar([(i, by[i]["score"]) for i, _, _ in ATTR]))
    p.append('</div>')
    p.append('<h2>At a glance</h2><div class="grid">' + "".join(f'<div class="card"><span class="n">{esc(v)}</span><span class="l">{esc(k)}</span></div>' for k, v in stats) + '</div>')
    p.append('<h2>Habits in your sessions</h2><div class="grid">' + "".join(f'<div class="card pct"><span class="l">{esc(k)}</span>{bar(v)}<span class="n">{v}%</span></div>' for k, v in pcts) + '</div>')
    p.append('<h2>Strengths</h2>' + ul(sc.get("strengths", [])))
    p.append('<h2>Three habits for next sprint</h2>' + ol(sc.get("habits_to_try", [])))
    p.append(f'<div class="pc" style="margin-top:12px"><b>Stop doing:</b> {esc(sc.get("stop_doing",""))}</div>')
    p.append('</section>')

    # Attributes
    p.append('<section class="panel" id="p-attributes" role="tabpanel" hidden>')
    p.append('<div class="legend"><span><i class="dot" style="background:var(--bad)"></i>1&ndash;2 needs work</span>'
             '<span><i class="dot" style="background:var(--mid)"></i>3 solid</span>'
             '<span><i class="dot" style="background:var(--good)"></i>4&ndash;5 strong</span></div>')
    p.append("".join(attr_card(i, n, w) for i, n, w in ATTR))
    p.append('</section>')

    # Archetype
    p.append('<section class="panel" id="p-archetype" role="tabpanel" hidden>' + arch_html + '</section>')

    # Sessions
    p.append('<section class="panel" id="p-sessions" role="tabpanel" hidden>')
    p.append('<h2>Best sessions</h2>' + sess(sc.get("best_sessions", []), "good"))
    p.append('<h2>Sessions to learn from</h2>' + sess(sc.get("worst_sessions", []), "bad"))
    p.append('</section>')

    # Rewrites
    p.append('<section class="panel" id="p-rewrites" role="tabpanel" hidden>')
    p.append('<h2>Sharper versions of your real prompts</h2>' + rewrites)
    p.append('</section>')

    # Automate
    p.append('<section class="panel" id="p-automate" role="tabpanel" hidden>')
    p.append('<h2>Turn these into skills or CLAUDE.md rules</h2>' + ul(sc.get("automation_candidates", [])))
    rr = S.get("repeated_short_replies") or []
    if rr:
        rows = "".join(f'<tr><td>{esc(r["text"])}</td><td style="text-align:right;white-space:nowrap">{r["count"]}&times;</td></tr>' for r in rr)
        p.append('<h2>Your most repeated short asks</h2>')
        p.append('<p class="sub" style="margin-bottom:6px">Short messages you send again and again. The ones at the top are the strongest command or rule candidates.</p>')
        p.append(f'<table><thead><tr><th>Ask</th><th style="text-align:right">Times</th></tr></thead><tbody>{rows}</tbody></table>')
    p.append('<div class="pc">Run <b>/builder-advisor</b> to turn this report into prompt templates, CLAUDE.md rules, skill drafts and a 2-week plan.</div>')
    p.append('</section>')

    p.append('<p class="note">Private report. It quotes your own prompts. Share <code>share.html</code> (opens in any browser) or <code>share.md</code> instead &mdash; scores and habits only, no prompt text.</p>')
    p.append(f'</div><script>{JS}</script></body></html>')
    open(os.path.join(out, pre + "report.html"), "w").write("".join(p))

    # ---------- share.html (anonymised, styled, opens in any browser) ----------
    sb = []
    sb.append(f'<div class="pc"><b>Overall {overall}/100</b> · Archetype <b>{esc(arch_name)}</b> · {esc(period)} · generated {date.today()}</div>')
    sb.append(f'<p class="sub" style="margin-top:8px">Coverage: {esc(coverage)}</p>')
    srows = "".join(
        f'<tr><td>{i} {esc(n)}</td><td style="white-space:nowrap">{"&#9679;"*by[i]["score"]}{"&#9675;"*(5-by[i]["score"])} {by[i]["score"]}/5</td>'
        f'<td>{esc(by[i].get("confidence","-"))}</td><td>{esc(by[i].get("next_step",""))}</td></tr>'
        for i, n, _ in ATTR)
    sb.append('<h2>Scores</h2><table><thead><tr><th>Attribute</th><th>Score</th><th>Confidence</th>'
              f'<th>Next step</th></tr></thead><tbody>{srows}</tbody></table>')
    ushape = [("Sessions", S["sessions"]), ("Active days", S["active_days"]), ("Avg turns", S["avg_user_turns"]),
              ("Corrections / session", S["avg_corrections_per_session"]), ("Plan mode", f'{S["pct_sessions_plan_mode"]}%'),
              ("Tests run", f'{S["pct_sessions_running_tests"]}%'), ("Shipped signal", f'{S["pct_sessions_shipped_signal"]}%')]
    sb.append('<h2>Usage shape</h2><div class="grid">' +
              "".join(f'<div class="card"><span class="n">{esc(v)}</span><span class="l">{esc(k)}</span></div>' for k, v in ushape) + '</div>')
    sb.append('<h2>Strengths</h2>' + ul(sc.get("strengths", [])))
    sb.append("<h2>Habits I'm trying next sprint</h2>" + ol(sc.get("habits_to_try", [])))
    sb.append(f'<div class="pc" style="margin-top:12px"><b>Stop doing:</b> {esc(sc.get("stop_doing",""))}</div>')
    sb.append('<h2>Turn into skills or CLAUDE.md rules</h2>' + ul(sc.get("automation_candidates", [])))
    share_note = ('Anonymised share card. Scores and habits only, no prompt text. The full private report '
                  '(<code>report.html</code>) stays on your machine. A markdown copy (<code>share.md</code>) '
                  'sits beside this file for pasting into chat.')
    share_html = shell(title=f"Builder Reflect: {alias}", body="".join(sb),
                       kicker="Builder Loop · Share", h1=f"Builder Reflect: {alias}",
                       sub=f"{period} · generated {date.today()}", note=share_note)
    open(os.path.join(out, pre + "share.html"), "w").write(share_html)

    share = {"alias": alias, "role": sc.get("role", "unspecified"), "date": str(date.today()),
             "scope": digest.get("scope", "all"), "period": period, "overall": overall,
             "archetype": sc.get("archetype"), "scores": {i: by[i]["score"] for i, _, _ in ATTR},
             "confidence": {i: by[i].get("confidence") for i, _, _ in ATTR},
             "habits_to_try": sc.get("habits_to_try", []), "stop_doing": sc.get("stop_doing", ""),
             "filters": flt, "excluded_sessions": excluded_n, "machine_turns_skipped": machine_skipped,
             "usage": {k: S[k] for k in ("sessions", "active_days", "avg_user_turns", "avg_corrections_per_session",
                       "pct_sessions_plan_mode", "pct_sessions_running_tests", "pct_sessions_shipped_signal")}}
    json.dump(share, open(os.path.join(out, pre + "share.json"), "w"), indent=2)
    with open(os.path.join(out, "history.jsonl"), "a") as h:
        h.write(json.dumps({"date": str(date.today()), "scope": digest.get("scope", "all"), "overall": overall,
                            "archetype": sc.get("archetype"), "scores": {i: by[i]["score"] for i, _, _ in ATTR},
                            "window_days": flt.get("window_days"), "excluded_sessions": excluded_n,
                            "habits_to_try": sc.get("habits_to_try", [])}) + "\n")
    print(f"overall {overall}/100 -> {out}/{pre}report.html, {out}/{pre}share.html, {out}/{pre}share.md, {out}/{pre}share.json")

if __name__ == "__main__":
    main()
