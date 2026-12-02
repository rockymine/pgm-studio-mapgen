"""night/NOTES.md -> night/index.html: the same content as one self-contained page, the renders inlined.

    python night_page.py

Reads the small Markdown subset NOTES.md is written in: headings, paragraphs, bold, code, lists, tables, images.
"""
import base64
import html
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NIGHT = os.path.join(HERE, "..", "night")

STYLE = """
/* VOICE work: a study report read the morning after
   IDEA a survey sheet: the findings first, then the plates, each with its reading beside it
   PICTURE the board from above with knots and frames, full width under the title
   COLOUR pale pink ground, near-black ink, teal for links and rules, claret for what needs the author's eye
   TYPE Libre Franklin 800 for heads, Libre Franklin for text
   LAYOUT one reading column of 860px with plates breaking out to 1240px; stacks on a phone */
:root{color-scheme:light dark;--bg:light-dark(#ffe3dc,#1c1512);--ink:light-dark(#1a1817,#f3e9e4);--soft:light-dark(#5b4f4a,#c7b8b0);--teal:light-dark(#0d7680,#5fc4cc);--claret:light-dark(#990f3d,#ff7aa5);--card:light-dark(#fff3ef,#271e1a);--rule:light-dark(#e8c3b8,#43342d)}
:root[data-theme=light]{color-scheme:light}
:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{background:var(--bg);color:var(--ink);font:16.5px/1.6 "Libre Franklin",system-ui,sans-serif;overflow-x:clip;margin:0}
.wrap{max-width:1240px;margin:0 auto;padding-block:clamp(28px,4vw,56px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.col{max-width:860px}
h1{font-weight:800;font-size:clamp(32px,4.6vw,48px);line-height:1.05;letter-spacing:-.02em;margin:0 0 .4em}
h2{font-weight:800;font-size:clamp(24px,3vw,30px);line-height:1.1;letter-spacing:-.01em;margin:2.2em 0 .5em;padding-top:.6em;border-top:2px solid var(--ink)}
h3{font-weight:700;font-size:19px;line-height:1.25;margin:1.8em 0 .4em}
h4{font-weight:700;font-size:17px;line-height:1.3;margin:1.5em 0 .3em}
p,li{max-width:70ch}
p{margin:.6em 0}
ul{padding-left:1.2em}
li{margin:.25em 0}
code{font:14px/1.4 ui-monospace,Consolas,monospace;background:var(--card);padding:1px 4px;border-radius:3px;overflow-wrap:anywhere}
a{color:var(--teal)}
strong{font-weight:700}
.scroll{overflow-x:auto;margin:1em 0}
table{border-collapse:collapse;font-size:14.5px;font-variant-numeric:tabular-nums}
th,td{text-align:left;padding:6px 10px;border-bottom:1px solid var(--rule);vertical-align:top}
th{font-weight:700;border-bottom:2px solid var(--ink)}
figure{margin:1.4em 0;max-width:1240px}
figure img{display:block;width:100%;height:auto;border:1px solid var(--rule);background:#141418}
figcaption{font-size:14px;color:var(--soft);margin-top:.4em;max-width:860px}
.ask{border-left:4px solid var(--claret);padding:.2em 0 .2em 1em;margin:1em 0}
.lede{font-size:19px;line-height:1.5}
@media(max-width:600px){table{font-size:13px}th,td{padding:6px 4px}}
"""


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", lambda m: f"<code>{m.group(1)}</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    return s


def image(alt, src):
    path = os.path.join(NIGHT, src)
    with open(path, "rb") as fh:
        data = base64.b64encode(fh.read()).decode()
    return (f'<figure><img alt="{html.escape(alt)}" src="data:image/png;base64,{data}">'
            f"<figcaption>{inline(alt)}</figcaption></figure>")


def convert(md):
    out, para, lst, table = [], [], [], []
    title = "Night study"

    def flush():
        nonlocal para, lst, table
        if para:
            text = " ".join(para)
            cls = ' class="ask"' if text.startswith("**Look:**") else ""
            out.append(f"<p{cls}>{inline(text)}</p>")
            para = []
        if lst:
            out.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in lst) + "</ul>")
            lst = []
        if table:
            rows = [r for r in table if not re.match(r"^\|\s*-", r)]
            cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
            head = "".join(f"<th>{inline(c)}</th>" for c in cells[0])
            body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in cells[1:])
            out.append(f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')
            table = []

    for line in md.splitlines():
        m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", line)
        if m:
            flush(); out.append(image(m.group(1), m.group(2))); continue
        if line.startswith("|"):
            if para or lst:
                flush()
            table.append(line); continue
        if table:
            flush()
        h = re.match(r"^(#{1,4}) (.*)", line)
        if h:
            flush()
            n = len(h.group(1))
            if n == 1:
                title = h.group(2)
            out.append(f"<h{n}>{inline(h.group(2))}</h{n}>"); continue
        if re.match(r"^\s*[-*] ", line):
            if para:
                flush()
            lst.append(re.sub(r"^\s*[-*] ", "", line)); continue
        if lst and line.startswith("  ") and line.strip():
            lst[-1] += " " + line.strip(); continue
        if not line.strip():
            flush(); continue
        para.append(line.strip())
    flush()
    return title, "\n".join(out)


def main():
    with open(os.path.join(NIGHT, "NOTES.md"), encoding="utf-8") as fh:
        title, body = convert(fh.read())
    page = (f"<title>DTM Night Study</title>\n<meta name=\"claude:viewport-fit-sides\" content=\"cover\">\n"
            f'<link rel="preconnect" href="https://fonts.googleapis.com">\n'
            f'<link href="https://fonts.googleapis.com/css2?family=Libre+Franklin:wght@400;700;800&display=swap" '
            f'rel="stylesheet">\n<style>{STYLE}</style>\n<div class="wrap"><div class="col">\n{body}\n</div></div>\n')
    with open(os.path.join(NIGHT, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(page)
    print("index.html", len(page) // 1024, "KB")


if __name__ == "__main__":
    main()
