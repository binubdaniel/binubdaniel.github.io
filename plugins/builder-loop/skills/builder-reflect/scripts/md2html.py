#!/usr/bin/env python3
"""Wrap a Markdown file in the Builder Loop HTML shell: a self-contained, styled page that
opens in any browser, no editor needed. Used for the advisor's advice.md / session-advice.md.

Usage:
  python3 md2html.py IN.md OUT.html [--title T] [--kicker K] [--h1 H] [--sub S] [--note HTML]

Pure stdlib. Supports the subset the advisor emits: headings, paragraphs, **bold**, *em*,
`inline code`, fenced ``` code blocks, > blockquotes (the Instead of / Try blocks),
- / 1. lists (incl. - [ ] / - [x] checklists), | tables |, --- rules and [links](url).
"""
import argparse, html, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # find theme.py even under python -I
from theme import shell, tabbed

_CODE = re.compile(r'`([^`]+)`')
_BOLD = re.compile(r'\*\*(.+?)\*\*')
_EM = re.compile(r'(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)')
_LINK = re.compile(r'\[([^\]]+)\]\(([^)\s]+)\)')
_HEAD = re.compile(r'(#{1,6})\s+(.*)')
_HR = re.compile(r'\s*[-*_](?:\s*[-*_]){2,}\s*$')
_LIST = re.compile(r'\s*([-*+]|\d+\.)\s+(.*)')
_TASK = re.compile(r'\[([ xX])\]\s+(.*)')
_QUOTE = re.compile(r'\s*>')
_FENCE = re.compile(r'\s*```')
_TSEP = re.compile(r'\s*\|?\s*:?-{2,}')


def _inline(t):
    """Escape, then apply inline markdown. Code spans are stashed so their contents are literal."""
    codes = []

    def stash(m):
        codes.append(m.group(1))
        return f'\x00{len(codes) - 1}\x00'

    t = _CODE.sub(stash, t)
    t = html.escape(t)
    t = _LINK.sub(lambda m: f'<a href="{html.escape(m.group(2), quote=True)}">{m.group(1)}</a>', t)
    t = _BOLD.sub(r'<strong>\1</strong>', t)
    t = _EM.sub(r'<em>\1</em>', t)
    t = re.sub(r'\x00(\d+)\x00', lambda m: f'<code>{html.escape(codes[int(m.group(1))])}</code>', t)
    return t


def _tab_label(title):
    """A short, tab-friendly label from a (possibly long) section heading."""
    t = re.sub(r'\s*\([^)]*\)', '', title).strip()      # drop "(A1 3/5 ...)" detail
    m = re.match(r'(Lever\s+\d+)', t)
    if m:
        t = m.group(1)                                  # "Lever 1: ..." -> "Lever 1"
    elif ':' in t:
        t = t.split(':', 1)[0].strip()                  # keep the phrase before the colon
    if len(t) > 26:
        t = t[:25].rstrip(' ,;:') + '…'
    return t


def _row(s):
    s = s.strip()
    if s.startswith('|'):
        s = s[1:]
    if s.endswith('|'):
        s = s[:-1]
    return [c.strip() for c in s.split('|')]


def render(md, hard_breaks=False):
    # hard_breaks: join soft-wrapped lines with <br> (used inside blockquotes, where each line is
    # a discrete field). Prose joins with a space, as standard Markdown does.
    lines = md.replace('\r\n', '\n').split('\n')
    out = []
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        if line.strip() == '':
            i += 1
            continue
        if _FENCE.match(line):
            i += 1
            buf = []
            while i < n and not _FENCE.match(lines[i]):
                buf.append(lines[i])
                i += 1
            i += 1  # closing fence
            out.append('<pre><code>' + html.escape('\n'.join(buf)) + '</code></pre>')
            continue
        m = _HEAD.match(line)
        if m:
            lvl = min(len(m.group(1)), 4)
            out.append(f'<h{lvl}>{_inline(m.group(2).strip())}</h{lvl}>')
            i += 1
            continue
        if _HR.match(line):
            out.append('<hr>')
            i += 1
            continue
        if _QUOTE.match(line):
            buf = []
            while i < n and _QUOTE.match(lines[i]):
                buf.append(re.sub(r'\s*>\s?', '', lines[i], count=1))
                i += 1
            out.append('<blockquote>' + render('\n'.join(buf), hard_breaks=True) + '</blockquote>')
            continue
        if '|' in line and i + 1 < n and '|' in lines[i + 1] and _TSEP.match(lines[i + 1]):
            header = _row(line)
            i += 2
            body = []
            while i < n and '|' in lines[i] and lines[i].strip():
                body.append(_row(lines[i]))
                i += 1
            th = ''.join(f'<th>{_inline(c)}</th>' for c in header)
            trs = ''.join('<tr>' + ''.join(f'<td>{_inline(c)}</td>' for c in r) + '</tr>' for r in body)
            out.append(f'<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>')
            continue
        if _LIST.match(line):
            ordered = bool(re.match(r'\s*\d+\.', line))
            items = []
            while i < n:
                mm = _LIST.match(lines[i])
                if not mm:
                    break
                items.append(mm.group(2))
                i += 1
            lis = []
            for it in items:
                tm = _TASK.match(it)
                if tm:
                    box = '&#9745;' if tm.group(1).lower() == 'x' else '&#9744;'
                    lis.append(f'<li class="task">{box} {_inline(tm.group(2))}</li>')
                else:
                    lis.append(f'<li>{_inline(it)}</li>')
            tag = 'ol' if ordered else 'ul'
            out.append(f'<{tag}>' + ''.join(lis) + f'</{tag}>')
            continue
        # paragraph: gather until a blank line or a block starter
        buf = [line]
        i += 1
        while i < n:
            nxt = lines[i]
            if nxt.strip() == '' or _HEAD.match(nxt) or _QUOTE.match(nxt) or _FENCE.match(nxt) \
                    or _LIST.match(nxt) or _HR.match(nxt):
                break
            buf.append(nxt)
            i += 1
        joiner = '<br>' if hard_breaks else ' '
        out.append('<p>' + joiner.join(_inline(b.strip()) for b in buf) + '</p>')
    return '\n'.join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('infile')
    ap.add_argument('outfile')
    ap.add_argument('--title')
    ap.add_argument('--kicker', default='Builder Loop')
    ap.add_argument('--h1')
    ap.add_argument('--sub', default='')
    ap.add_argument('--note', default='')
    ap.add_argument('--tabs', action='store_true',
                    help='Split the document into sticky tabs, one per "## " section (like report.html).')
    a = ap.parse_args()

    md = open(a.infile, encoding='utf-8').read()
    h1 = a.h1
    if not h1:
        # Lift the first top-level heading into the page header, strip it from the body.
        parts = md.split('\n')
        for idx, ln in enumerate(parts):
            m = re.match(r'#\s+(.*)', ln)
            if m:
                h1 = m.group(1).strip()
                del parts[idx]
                md = '\n'.join(parts)
                break
    h1 = h1 or 'Builder Loop'

    # Split into tabs on top-level "## " headings when asked (and there is more than one).
    heads = [i for i, ln in enumerate(md.split('\n')) if re.match(r'##\s+', ln)]
    if a.tabs and len(heads) > 1:
        lines = md.split('\n')
        preamble, sections = [], []
        for ln in lines:
            if re.match(r'##\s+', ln):
                sections.append([re.sub(r'^##\s+', '', ln).strip(), []])
            elif sections:
                sections[-1][1].append(ln)
            else:
                preamble.append(ln)
        lead = render('\n'.join(preamble)) if any(x.strip() for x in preamble) else ''
        secs = [(f't{idx}', _tab_label(title),
                 f'<h2>{_inline(title)}</h2>' + render('\n'.join(bodylines)))
                for idx, (title, bodylines) in enumerate(sections)]
        doc = tabbed(title=a.title or h1, sections=secs, kicker=a.kicker, h1=h1,
                     sub=a.sub, lead=lead, note=a.note)
    else:
        doc = shell(title=a.title or h1, body=render(md), kicker=a.kicker, h1=h1, sub=a.sub, note=a.note)

    open(a.outfile, 'w', encoding='utf-8').write(doc)
    print(f'wrote {a.outfile}')


if __name__ == '__main__':
    main()
