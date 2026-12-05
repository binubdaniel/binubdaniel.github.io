#!/usr/bin/env python3
"""Shared Builder Loop HTML theme: one visual family for report.html, share.html and advice.html.

BASE_CSS holds the shell (colours, typography, cards, markdown elements). render.py appends its
own report-only rules; share.html and md2html.py use the `shell()` wrapper below as-is.
"""
import html

# Base shell + generic markdown element styling. Light + dark via prefers-color-scheme.
BASE_CSS = """
:root{--bg:#f7f6f2;--fg:#1c1c1a;--mut:#6b6b64;--card:#fff;--line:#e7e4db;--soft:#f0eee8;
--acc:#3b5bdb;--good:#2b8a3e;--mid:#d9830b;--bad:#c92a2a;--r:14px}
@media (prefers-color-scheme:dark){:root{--bg:#141413;--fg:#edece7;--mut:#9a9a92;--card:#1e1e1c;
--line:#322f2a;--soft:#232320;--acc:#8aa0ff;--good:#51cf66;--mid:#ffa94d;--bad:#ff6b6b}}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif;-webkit-font-smoothing:antialiased}
.wrap{max-width:900px;margin:0 auto;padding:0 18px}
header.top{padding:34px 0 8px}
.kicker{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--mut)}
h1{font-size:30px;margin:6px 0 0;font-weight:650;letter-spacing:-.01em}
.sub{color:var(--mut);font-size:13px;margin-top:4px}
.panel{padding:22px 0 64px}.panel[hidden]{display:none}
h2{font-size:17px;margin:26px 0 12px;font-weight:600}h2:first-child{margin-top:8px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:13px}
.card .n{font-size:22px;font-weight:650;display:block;font-variant-numeric:tabular-nums}
.card .l{color:var(--mut);font-size:12.5px}.card.pct .n{font-size:18px}
.bar{height:7px;background:var(--line);border-radius:4px;overflow:hidden;margin:7px 0}
.bar>span{display:block;height:100%;background:var(--acc);border-radius:4px}
.pill{display:inline-block;padding:1px 9px;border-radius:999px;font-size:12px;border:1px solid var(--line);color:var(--mut);margin-left:4px}
ul.plain{margin:8px 0;padding-left:18px}ul.plain li{margin:5px 0}ol{padding-left:20px}ol li{margin:6px 0}
.pc{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;margin-top:12px}
.pc h4{margin:0 0 8px;font-size:12px;letter-spacing:.07em;text-transform:uppercase;color:var(--mut)}
.pc ul{margin:0;padding-left:18px}.pc li{margin:5px 0}.pc.grow{border-color:var(--acc)}
pre{white-space:pre-wrap;background:var(--soft);border:1px solid var(--line);border-radius:10px;padding:12px;margin:5px 0 0;font-size:13px;line-height:1.5}
.note{color:var(--mut);font-size:13px;border-top:1px solid var(--line);margin-top:30px;padding-top:14px}
.note code{background:var(--soft);padding:1px 5px;border-radius:5px}
.doc{font-size:15.5px}
.doc p{margin:12px 0}
.doc ul,.doc ol{padding-left:20px;margin:10px 0}.doc li{margin:5px 0}
.doc li.task{list-style:none;margin-left:-4px}
.lead{color:var(--mut);font-size:14.5px;line-height:1.55;margin:16px 0 2px;max-width:72ch}
.lead p{margin:8px 0}.lead p:first-child{margin-top:0}
h3{font-size:15px;margin:22px 0 8px;font-weight:600}
h4{font-size:13px;margin:18px 0 6px;font-weight:600}
a{color:var(--acc);text-decoration:none}a:hover{text-decoration:underline}
code{background:var(--soft);padding:1px 6px;border-radius:5px;font-size:.92em}
blockquote{margin:16px 0;padding:11px 16px;border-left:3px solid var(--acc);background:var(--card);border-radius:0 10px 10px 0}
blockquote p{margin:7px 0}blockquote p:first-child{margin-top:0}blockquote p:last-child{margin-bottom:0}
blockquote code{background:var(--soft)}
hr{border:0;border-top:1px solid var(--line);margin:26px 0}
table{border-collapse:collapse;width:100%;margin:14px 0;font-size:14px}
th,td{border:1px solid var(--line);padding:7px 10px;text-align:left;vertical-align:top}
th{background:var(--soft);font-weight:600}
@media print{.tabs{display:none}.panel,.panel[hidden]{display:block!important;page-break-inside:avoid}body{background:#fff}}
"""

# Sticky tabbed navigation, shared by report.html and the tabbed advice page.
TABS_CSS = """
.tabs{position:sticky;top:0;z-index:5;display:flex;gap:4px;overflow-x:auto;background:var(--bg);
border-bottom:1px solid var(--line);margin-top:18px;padding:7px 0;scrollbar-width:none}
.tabs::-webkit-scrollbar{display:none}
.tab{appearance:none;border:0;background:transparent;color:var(--mut);font:inherit;font-size:14px;
padding:9px 14px;border-radius:9px;cursor:pointer;white-space:nowrap}
.tab:hover{color:var(--fg);background:var(--soft)}
.tab[aria-selected="true"]{color:var(--fg);background:var(--card);box-shadow:inset 0 0 0 1px var(--line)}
"""

TABS_JS = """
(function(){
  var tabs=[].slice.call(document.querySelectorAll('.tab'));
  var panels=[].slice.call(document.querySelectorAll('.panel'));
  function show(id){
    var found=false;
    tabs.forEach(function(t){var on=t.getAttribute('data-t')===id;t.setAttribute('aria-selected',on?'true':'false');if(on){found=true;t.scrollIntoView({block:'nearest',inline:'nearest'});}});
    panels.forEach(function(p){p.hidden=p.id!==('p-'+id);});
    if(found&&history.replaceState)history.replaceState(null,'','#'+id);
    return found;
  }
  tabs.forEach(function(t){t.addEventListener('click',function(){show(t.getAttribute('data-t'));window.scrollTo({top:0,behavior:'smooth'});});});
  window.addEventListener('hashchange',function(){show((location.hash||'').replace('#',''));});
  var init=(location.hash||'').replace('#','');
  if(!show(init))show(tabs[0].getAttribute('data-t'));
})();
"""


def shell(title, body, kicker="Builder Loop", h1="", sub="", note="", extra_css=""):
    """Wrap pre-rendered body HTML in a complete, self-contained document.

    title/kicker/h1/sub are escaped. body and note are trusted HTML the caller built.
    """
    e = html.escape
    css = BASE_CSS + extra_css
    parts = ['<!doctype html><html lang="en"><head><meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width,initial-scale=1">',
             f'<title>{e(title)}</title><style>{css}</style></head><body>',
             '<div class="wrap"><header class="top">',
             f'<div class="kicker">{e(kicker)}</div>']
    if h1:
        parts.append(f'<h1>{e(h1)}</h1>')
    if sub:
        parts.append(f'<div class="sub">{e(sub)}</div>')
    parts.append('</header><main class="panel doc">')
    parts.append(body)
    parts.append('</main>')
    if note:
        parts.append(f'<p class="note">{note}</p>')
    parts.append('</div></body></html>')
    return "".join(parts)


def tabbed(title, sections, kicker="Builder Loop", h1="", sub="", lead="", note="", extra_css=""):
    """Build a sticky-tabbed document, same machinery as report.html.

    sections: list of (id, label, body_html). The first panel shows by default.
    lead: optional trusted HTML shown under the header, above the tab bar.
    """
    e = html.escape
    css = BASE_CSS + TABS_CSS + extra_css
    parts = ['<!doctype html><html lang="en"><head><meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width,initial-scale=1">',
             f'<title>{e(title)}</title><style>{css}</style></head><body>',
             '<div class="wrap"><header class="top">',
             f'<div class="kicker">{e(kicker)}</div>']
    if h1:
        parts.append(f'<h1>{e(h1)}</h1>')
    if sub:
        parts.append(f'<div class="sub">{e(sub)}</div>')
    parts.append('</header>')
    if lead:
        parts.append(f'<div class="doc lead">{lead}</div>')
    parts.append('<nav class="tabs" role="tablist">'
                 + "".join(f'<button class="tab" role="tab" data-t="{e(sid)}">{e(label)}</button>'
                           for sid, label, _ in sections)
                 + '</nav>')
    for idx, (sid, _label, body) in enumerate(sections):
        hidden = "" if idx == 0 else " hidden"
        parts.append(f'<section class="panel doc" id="p-{e(sid)}" role="tabpanel"{hidden}>{body}</section>')
    if note:
        parts.append(f'<p class="note">{note}</p>')
    parts.append(f'</div><script>{TABS_JS}</script></body></html>')
    return "".join(parts)
