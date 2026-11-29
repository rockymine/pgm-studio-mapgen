#!/usr/bin/env python3
# Figure boxes for the story, built from film/history/sources/figures/. Each returns HTML for one <figure class="viz-root">.
import html, json, os

e = html.escape
SRC = '/home/user/pgm-studio-mapgen/film/history'
REP = SRC + '/sources/figures/representations/'


def _load(name):
    p = REP + name
    return json.load(open(p)) if os.path.isfile(p) else None


def box(title, sub, body, note, cls=''):
    return (f'<figure class="viz-root figbox {cls}"><figcaption><b>{e(title)}</b><span>{e(sub)}</span></figcaption>'
            f'{body}<p class="vnote">{note}</p></figure>')


# ---- chapter 1: the first layout written as characters ----
def ascii_2024():
    t = _load('text-notation.json')
    if not t: return ''
    ex = next((x for x in t['examples'] if x['date'].startswith('2024')), None)
    if not ex: return ''
    grid = '\n'.join(l[4:] if l.startswith('    ') else l for l in ex['grid'])
    body = f'<div class="panels"><div class="panel"><pre class="mono" aria-label="A map drawn in text characters">{e(grid)}</pre></div></div>'
    note = ('Claude\'s reading of one of the two maps it was shown, drawn in characters. B and P are one team\'s wool rooms, '
            'V and O the other\'s, C the central area, and the lines are lanes with the void left blank. '
            'It is the first time in the record that a layout was written as text.')
    return box('A map as characters', 'From the chat of 30 August 2024', body, note, 'narrowfig')


# ---- chapter 6: Townside written down five ways, with the plan model ----
KINDS = [('wool', 'Wool box'), ('spawn', 'Spawn box'), ('frontline', 'Frontline box'), ('mid', 'Mid box')]


def _plan_svg(p):
    C, gl, gr, gt, gb = 7, 118, 84, 8, 8                      # px per cell, gutters
    xs = [b['x'] for b in p['boxes']] + [-b['x'] - b['w'] for b in p['boxes']]
    xe = [b['x'] + b['w'] for b in p['boxes']] + [-b['x'] for b in p['boxes']]
    zs = [b['z'] for b in p['boxes']] + [-b['z'] - b['h'] for b in p['boxes']]
    ze = [b['z'] + b['h'] for b in p['boxes']] + [-b['z'] for b in p['boxes']]
    x0, x1, z0, z1 = min(xs), max(xe), min(zs), max(ze)
    W, H = gl + (x1 - x0) * C + gr, gt + (z1 - z0) * C + gb
    X = lambda x: gl + (x - x0) * C
    Z = lambda z: gt + (z - z0) * C
    out = [f'<svg class="plan" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="The plan of Townside as rectangles: ground pieces, wool room, spawn room and build zone, with the wool, spawn, frontline and mid boxes drawn around one team\'s side">']
    def rect(b, cls, turn=False):
        x, z = (-b['x'] - b['w'], -b['z'] - b['h']) if turn else (b['x'], b['z'])
        return f'<rect class="{cls}" x="{X(x)}" y="{Z(z)}" width="{b["w"] * C}" height="{b["h"] * C}"/>'
    zones = [dict(z, kind='zone', layer='piece') for z in p.get('zones', [])]
    pieces = [b for b in p['boxes'] if b.get('layer') == 'piece'] + zones
    order = {'buffer': 0, 'zone': 0, 'piece': 1, 'wool-room': 2, 'spawn': 2}
    for turn in (True, False):
        for b in sorted(pieces, key=lambda b: order.get(b['kind'], 1)):
            cls = {'buffer': 'pv', 'zone': 'pz', 'piece': 'pg', 'wool-room': 'pw', 'spawn': 'ps'}.get(b['kind'], 'pg')
            out.append(rect(b, cls + (' turned' if turn else ''), turn))
    # the four annotation boxes of one team's side, each labelled in the gutter with a leader
    ann = {b['kind']: b for b in p['boxes'] if b.get('layer') == 'box'}
    side = {'wool': 'l', 'frontline': 'l', 'mid': 'l', 'spawn': 'r'}
    for kind, label in KINDS:
        b = ann.get(kind)
        if not b: continue
        out.append(rect(b, f'ab a-{kind}'))
        cy = Z(b['z'] + (b['h'] / 2 if kind != 'frontline' else 1.2))
        if kind == 'mid': cy = Z(b['z'] + b['h'] - 1.5)
        if side[kind] == 'l':
            out.append(f'<line class="lead" x1="{gl - 8}" y1="{cy}" x2="{X(b["x"])}" y2="{cy}"/><line class="key a-{kind}" x1="4" y1="{cy}" x2="18" y2="{cy}"/><text x="22" y="{cy + 4}">{e(label)}</text>')
        else:
            lx = X(x1) + 8
            out.append(f'<line class="lead" x1="{X(b["x"] + b["w"])}" y1="{cy}" x2="{lx}" y2="{cy}"/><line class="key a-{kind}" x1="{lx + 2}" y1="{cy}" x2="{lx + 16}" y2="{cy}"/><text x="{lx + 2}" y="{cy + 16}">{e(label)}</text>')
    out.append('</svg>')
    return ''.join(out)


def townside(thumb):
    p, t = _load('plan-example.json'), _load('text-notation.json')
    if not p or not t: return ''
    imgs = [('film/history/sources/early-experiments/claude-links-2026-11-28/2024-08-30-chat-image-1.png', 'Built small in Minecraft', 'Townside Mini, shown to Claude on 30 August 2024.'),
            ('film/history/sources/early-experiments/2025-02-11-townside-simplified-grid.png', 'A grid of blocks', 'One team\'s side reduced to cells, February 2025: stone for lane, black for void.'),
            ('film/history/sources/early-experiments/2025-02-11-townside-grid-and-graph.png', 'A graph', 'The same cells as nodes and edges in redstone, with a green carpet for the edge that closes a loop.')]
    panels = ''
    for path, head, cap in imgs:
        th = thumb(path, 900)
        if th: panels += f'<div class="panel"><p class="ph">{e(head)}</p><img src="{th}" alt="{e(cap)}" loading="lazy"><p class="pc">{e(cap)}</p></div>'
    ex = next((x for x in t['examples'] if 'PlanBoardAscii' in x['name']), None)
    grid = '\n'.join(l[8:-2].rstrip() if len(l) > 10 else l for l in ex['grid'][2:]) if ex else ''
    legend = ''.join(f'<span><i class="key a-{k}"></i>{e(n)}</span>' for k, n in KINDS) + '<span><i class="sw pg"></i>Ground piece</span><span><i class="sw pz"></i>Build zone</span><span><i class="sw pv"></i>Void kept clear</span>'
    row2 = (f'<div class="panel wide2"><p class="ph">A plan of rectangles</p><div class="legend">{legend}</div><div class="scroll">{_plan_svg(p)}</div>'
            f'<p class="pc">Townside traced into the studio\'s plan on 10 August 2026, in cells of {p.get("cell", 5)} blocks. The lower half is the upper half turned 180°.</p></div>'
            f'<div class="panel"><p class="ph">Characters</p><div class="scroll"><pre class="mono tiny" aria-label="The same plan printed as text characters">{e(grid)}</pre></div>'
            f'<p class="pc">The same plan printed as text, one letter a piece: W the wool room, S the spawn, + build zone, o enclosed void.</p></div>')
    body = f'<div class="panels three">{panels}</div><div class="panels plus">{row2}</div>'
    note = ('One map of rockymine\'s, Townside, in each form a layout took. The plan is the form the studio works in: ground is laid as rectangles, '
            'and four boxes say what each part of a team\'s side is for, the wool approach, the spawn, the frontline and the middle. '
            'The plan states no box for the hub; the ground between frontline and spawn is the hub. The characters are what an agent reads back. '
            'A sixth form, a drawing on squared paper, is the one the Base maps of chapter 5 began as.')
    return box('Townside, written down five ways', 'August 2024 to August 2026', body, note)


# ---- chapter 6: the shapes of a wool approach ----
ROLE = {'entry': 'entry', 'entry-bar': 'entry', 'room': 'room'}


def _shape_svg(sh):
    C = 11
    w = max(b['x'] + b['w'] for b in sh['boxes']); h = max(b['z'] + b['h'] for b in sh['boxes'])
    out = [f'<svg viewBox="0 0 {w * C + 2} {h * C + 2}" width="{w * C + 2}" height="{h * C + 2}" role="img" aria-label="{e(sh["name"])}: {e(sh["summary"])}">']
    for b in sh['boxes']:
        out.append(f'<rect class="sb s-{ROLE.get(b["kind"], "lane")}" x="{b["x"] * C + 1}" y="{b["z"] * C + 1}" width="{b["w"] * C}" height="{b["h"] * C}"/>')
    return ''.join(out) + '</svg>'


def shapes():
    s, t = _load('shapes.json'), _load('text-notation.json')
    if not s: return ''
    grids = {}
    for ex in (t or {}).get('examples', []):
        if 't/v/w' in ex['name']:
            for key in ('scythe', 'donut', 'H'):
                if key.lower() in ex['name'].lower().split(',')[0]: grids[key.lower()] = ex['grid']
    cards = ''
    for sh in s['shapes']:
        g = grids.get(sh['name'].lower())
        letters = f'<pre class="mono letters" aria-label="{e(sh["name"])} as letters">{e(chr(10).join(g))}</pre>' if g else ''
        cards += f'<div class="shape"><div class="sfig">{_shape_svg(sh)}{letters}</div><p class="ph">{e(sh["name"])}</p><p class="pc">{e(sh["summary"])}</p></div>'
    legend = '<span><i class="sw s-entry"></i>Entry, where it docks the map</span><span><i class="sw s-lane"></i>Lane</span><span><i class="sw s-room"></i>Wool room</span>'
    body = f'<div class="legend">{legend}</div><div class="shapes">{cards}</div>'
    note = ('The way to a wool room, as the generator knows it: a few named shapes, each made of rectangles. Beside three of them is the same shape '
            'in the letters of 10 July 2026, t for terrain, v for void and w for the wool. The shapes were written as such grids of letters, and a '
            'generator turned the grids into plans; the catalogue is still tested against eighteen of them.')
    return box('The shapes of a wool approach', 'The generator\'s catalogue, named between 26 June and 12 July 2026', body, note)


CSS = '''
.figbox .panels{display:grid;gap:14px 18px;margin-top:6px}
.figbox .panels.three{grid-template-columns:repeat(3,minmax(0,1fr))}
.figbox .panels.plus{grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);margin-top:18px;align-items:start}
.figbox .panel{min-width:0}
.figbox .panel img{display:block;width:100%;aspect-ratio:4/3;object-fit:cover;border:1px solid var(--line);background:var(--paper)}
.figbox .ph{font:700 14px/1.3 var(--display);color:var(--ink);margin:0 0 6px}
.figbox .pc{font:400 13px/1.45 var(--display);color:var(--soft);margin:6px 0 0}
.figbox .mono{font:500 13px/1.25 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;color:var(--ink);background:var(--paper);border:1px solid var(--line);padding:12px 14px;margin:0;white-space:pre;display:inline-block}
.figbox .mono.tiny{font-size:9.5px;line-height:1.08;padding:8px 10px}
.figbox.narrowfig .mono{font-size:12px}
.figbox .legend .sw{display:inline-block;width:12px;height:12px;vertical-align:-1px;margin-right:6px;border:1px solid var(--soft)}
.figbox{--k-wool:#257de0;--k-spawn:#f47230;--k-frontline:#00b894;--k-mid:#6a4ce2;--pg:#cdd6e4;--pz:#cdebd9;--pw:#b9d4f6;--ps:#f9cfb8}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]) .figbox{--k-wool:#338ced;--k-spawn:#e76624;--k-frontline:#00a888;--k-mid:#9887ef;--pg:#2c3648;--pz:#1d4332;--pw:#1d3b66;--ps:#5a2f1b}}
:root[data-theme="dark"] .figbox{--k-wool:#338ced;--k-spawn:#e76624;--k-frontline:#00a888;--k-mid:#9887ef;--pg:#2c3648;--pz:#1d4332;--pw:#1d3b66;--ps:#5a2f1b}
.figbox .key.a-wool{border-top-color:var(--k-wool)}.figbox .key.a-spawn{border-top-color:var(--k-spawn)}.figbox .key.a-frontline{border-top-color:var(--k-frontline)}.figbox .key.a-mid{border-top-color:var(--k-mid)}
.figbox .sw.pg,.plan .pg{fill:var(--pg);background:var(--pg)} .figbox .sw.pz,.plan .pz{fill:var(--pz);background:var(--pz)}
.plan{display:block;max-width:100%;height:auto} .plan rect{stroke:var(--sheet);stroke-width:1}
.figbox .sw.pv,.plan .pv{fill:var(--paper);background:var(--paper)} .plan .pv{stroke:var(--line)}
.plan .pw{fill:var(--pw)} .plan .ps{fill:var(--ps)} .plan .turned{opacity:.55}
.plan .ab{fill:none;stroke-width:2.5} .plan .a-wool{stroke:var(--k-wool)} .plan .a-spawn{stroke:var(--k-spawn)} .plan .a-frontline{stroke:var(--k-frontline)} .plan .a-mid{stroke:var(--k-mid)}
.plan line.key{stroke-width:3;stroke-linecap:round} .plan .lead{stroke:var(--soft);stroke-width:1}
.plan text{font:600 12px var(--display);fill:var(--ink)}
.figbox .shapes{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,190px),1fr));gap:20px 18px;margin-top:10px}
.figbox .sfig{display:flex;gap:12px;align-items:flex-end;min-height:104px}
.figbox .sfig svg{display:block;flex:none} .figbox .letters{font-size:13px;line-height:1.15;padding:6px 8px}
.figbox .sb{stroke:var(--sheet);stroke-width:2} .figbox .s-entry{fill:var(--k-spawn);background:var(--k-spawn)} .figbox .s-lane{fill:var(--pg);background:var(--pg)} .figbox .s-room{fill:var(--k-wool);background:var(--k-wool)}
.figbox .shape .ph{margin-top:8px}
@media(max-width:700px){.figbox .panels.plus{grid-template-columns:1fr}.figbox .panels.three{grid-template-columns:1fr 1fr}}
.book .prose{max-width:860px}.book .prose p,.book .prose h2,.book .prose h3,.book .prose ul,.book .prose ol,.book .prose blockquote,.book .prose .figs{max-width:68ch}.book .prose .viz-root p{max-width:none}.book .prose .viz-root .vnote{max-width:84ch}
.figbox .scroll{margin:0}
'''
