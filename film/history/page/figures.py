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


# ---- introduction: the whole story as commits a week ----
import csv, datetime
FIG = SRC + '/sources/figures/'
REPOS = [('early', 'The first editors', ('CTW-Layout-Generator', 'MinecraftLayoutEditor')),
         ('analysis', 'The logger, match analysis and the first studio', ('ctwanalysis', 'pgm-map-studio')),
         ('studio', 'The studio', ('pgm-studio', 'pgm-studio-mobile')),
         ('boards', 'The boards repository', ('pgm-studio-mapgen',))]
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def activity():
    p = FIG + 'activity/commits-by-week-wide.csv'
    if not os.path.isfile(p): return ''
    rows = list(csv.DictReader(open(p, newline='')))
    extra = {}
    sup = FIG + 'activity/pgmlogger-by-week.csv'
    if os.path.isfile(sup):
        for r in csv.DictReader(open(sup, newline='')):
            extra[r['week_start']] = extra.get(r['week_start'], 0) + int(r['commits'])
    weeks = []
    for r in rows:
        d = datetime.date.fromisoformat(r['week_start'])
        vals = [sum(int(r.get(c) or 0) for c in cols) for _, _, cols in REPOS]
        vals[1] += extra.pop(r['week_start'], 0)       # the logger belongs with match analysis
        weeks.append((d, vals))
    assert not extra, extra
    top = max(sum(v) for _, v in weeks); step = 100; ymax = -(-top // step) * step
    n = len(weeks); total = sum(sum(v) for _, v in weeks)
    cols_html = ''
    for d, vals in weeks:
        segs = ''.join(f'<i class="seg r-{k}" style="height:{100 * v / ymax:.3f}%"></i>' for (k, _, _), v in zip(REPOS, vals) if v)
        tip = json.dumps({'t': f'Week of {d.day} {MON[d.month - 1]} {d.year}', 'v': vals, 's': sum(vals)})
        cols_html += f'<div class="col" tabindex="-1" data-tip="{e(tip)}">{segs}</div>'
    grid = ''.join(f'<div class="gl" style="bottom:{100 * v / ymax:.2f}%"><span>{v}</span></div>' for v in range(0, ymax + 1, step))
    ticks = ''
    for i, (d, _) in enumerate(weeks):
        if d.day <= 7 and d.month in (1, 4, 7, 10):
            ticks += f'<span style="left:{100 * (i + .5) / n:.2f}%">{MON[d.month - 1]}{"<b>" + str(d.year) + "</b>" if d.month == 1 or i < 4 else ""}</span>'
    if not any(w[0].month == 10 and w[0].year == 2025 and w[0].day <= 7 for w in weeks):
        pass
    legend = ''.join(f'<span><i class="sw r-{k}"></i>{e(name)}</span>' for k, name, _ in REPOS)
    busiest = max(weeks, key=lambda w: sum(w[1]))
    run = best = 0; best_end = None
    for d, v in weeks:
        run = run + 1 if sum(v) == 0 else 0
        if run > best: best, best_end = run, d
    best_start = best_end - datetime.timedelta(days=7 * (best - 1)) if best_end else None
    # table view by month
    months = {}
    for d, vals in weeks:
        m = months.setdefault((d.year, d.month), [0] * len(REPOS))
        for i, v in enumerate(vals): m[i] += v
    table = ''.join(f'<tr><th scope="row">{MON[m - 1]} {y}</th>' + ''.join(f'<td>{v}</td>' for v in vals) + f'<td>{sum(vals)}</td></tr>' for (y, m), vals in sorted(months.items()))
    head = ''.join(f'<th>{e(name)}</th>' for _, name, _ in REPOS)
    names = json.dumps([name for _, name, _ in REPOS])
    body = (f'<div class="legend">{legend}</div><div class="cols" role="img" aria-label="Stacked columns of commits a week from September 2025 to November 2026, {total:,} commits in all; the table below holds the monthly figures." data-names="{e(names)}" data-keys="{e(json.dumps([k for k, _, _ in REPOS]))}">'
            f'<div class="plotarea">{grid}<div class="colrow">{cols_html}</div></div><div class="xax">{ticks}</div></div>'
            f'<details><summary>The figures by month</summary><div class="scroll"><table class="vtable"><thead><tr><th>Month</th>{head}<th>All</th></tr></thead><tbody>{table}</tbody></table></div><p class="vnote">A week is counted in the month of its Monday.</p></details>')
    note = (f'Every commit in the eight repositories of the story, {total:,} in all, by the week it was made. The first editors are the layout generator made with Gemini and the editor that writes blocks; match analysis includes the logger, which was being written in December and January; '
            f'with it counted, no stretch without a commit is longer than {best} week{"s" if best != 1 else ""}. The busiest week began on {busiest[0].day} {MON[busiest[0].month - 1]} {busiest[0].year}, with {sum(busiest[1])} commits: the week of the first fifteen boards. '
            f'A commit is a saved step of work, large or small, so the columns show when work was done, not how much it was worth.')
    return box('The work, week by week', 'Commits in all repositories, September 2025 to November 2026', body, note, 'actfig')


# ---- chapter 9: who built the boards ----
def models():
    p = FIG + 'models/summary.csv'
    if not os.path.isfile(p): return ''
    rows = {r['model']: r for r in csv.DictReader(open(p, newline=''))}
    def g(names):
        b = sum(int(rows[n]['boards_excluding_test_probe_reconstruction']) for n in names if n in rows)
        pl = sum(int(rows[n]['played_excluding_test_probe_reconstruction']) for n in names if n in rows)
        return b, pl
    groups = [('Opus 5', ['Claude Opus 5']), ('Opus 5.5', ['Claude Opus 5.5']), ('Opus, version not stated', ['Claude Opus (version not stated)']),
              ('Sonnet 4.5, 5 and 5.5', ['Claude Sonnet (version not stated)', 'Claude Sonnet 5', 'Claude Sonnet 5.5', 'Claude Sonnet 4.5']),
              ('Haiku 4.5', ['Claude Haiku (version not stated)', 'Claude Haiku 4.5']), ('Fable 5 and 5.1', ['Claude Fable 5.1', 'Claude Fable (version not stated)']),
              ('Grok', ['Grok']), ('Not recorded', ['unknown'])]
    data = [(name,) + g(ns) for name, ns in groups]
    top = max(b for _, b, _ in data); tb = sum(b for _, b, _ in data); tp = sum(pl for _, _, pl in data)
    bars = ''
    for name, b, pl in data:
        bars += (f'<div class="hrow"><span class="hl">{e(name)}</span><div class="ht"><i class="hb built" style="width:{100 * b / top:.2f}%"></i>'
                 f'<i class="hb played" style="width:{100 * pl / top:.2f}%"></i></div><span class="hv"><b>{b}</b>{" · " + str(pl) + " played" if pl else ""}</span></div>')
    legend = '<span><i class="sw built"></i>Boards built</span><span><i class="sw played"></i>Of those, played on the public servers</span>'
    body = f'<div class="legend">{legend}</div><div class="hbars">{bars}</div>'
    note = (f'The {tb} boards in the boards repository by the model that built them, as run reports, the boards\' own index and commit trailers name it; test and probe worlds are left out. '
            f'{tp} of them have a match on the public servers. Where a report names only the family, the versions are shown together. '
            f'The count says who was asked most often, not who built best; rockymine\'s own ranking of the models is in the text.')
    return box('Who built the boards', 'Studio boards by model, August to October 2026', body, note)


# ---- chapter 15: how long a match lasts ----
def durations():
    p = FIG + 'durations/summary-30plus-players.csv'
    if not os.path.isfile(p): return ''
    rows = {(r['gamemode'], r['group']): r for r in csv.DictReader(open(p, newline=''))}
    order = [('ctw', 'Capture the wool'), ('dtm/dtc', 'Destroy the monument or core')]
    grp = [('studio boards', 'Studio boards', 'studio'), ("people's maps", 'Maps by people', 'people')]
    xmax = 1260.0
    mmss = lambda s: f'{int(float(s)) // 60}:{int(float(s)) % 60:02d}'
    out = ''
    for mode, mname in order:
        out += f'<p class="ph dmode">{e(mname)}</p>'
        for gk, gname, cls in grp:
            r = rows.get((mode, gk))
            if not r: continue
            q1, med, q3 = float(r['q1_s']), float(r['median_s']), float(r['q3_s'])
            out += (f'<div class="hrow"><span class="hl">{e(gname)}</span><div class="ht rng"><i class="iqr d-{cls}" style="left:{100 * q1 / xmax:.2f}%;width:{100 * (min(q3, xmax) - q1) / xmax:.2f}%"></i>'
                    f'<i class="med d-{cls}" style="left:{100 * med / xmax:.2f}%"></i></div><span class="hv"><b>{mmss(med)}</b> · {int(r["matches"]):,} matches</span></div>')
    axis = ''.join(f'<span style="left:{100 * m * 60 / xmax:.2f}%">{m} min</span>' for m in (0, 5, 10, 15, 20))
    legend = '<span><i class="sw d-studio"></i>Studio boards</span><span><i class="sw d-people"></i>Maps by people</span><span><i class="dotkey"></i>Median, with the middle half of matches as the bar</span>'
    body = f'<div class="legend">{legend}</div><div class="hbars dur">{out}<div class="hrow"><span class="hl"></span><div class="dax">{axis}</div><span class="hv"></span></div></div>'
    s1, s2 = rows.get(('ctw', 'studio boards')), rows.get(('dtm/dtc', 'studio boards'))
    note = ('How long a match lasted, from the server\'s match records since June 2026, for matches with thirty or more players only. The limit matters: the studio\'s boards were played at test evenings with about forty players, '
            'while most matches on people\'s maps are small and short, and without the limit the comparison turns the other way. With crowds of the same size, a match on a studio board ended sooner. '
            f'The studio\'s side is small, {s1["matches"]} matches on {s1["distinct_maps"]} capture-the-wool boards and {s2["matches"]} on {s2["distinct_maps"]} destroy boards, each board played once or twice and set by hand or in an event rotation. '
            'The records do not say why a match ended.')
    return box('How long a match lasts', 'Matches with thirty or more players, June to November 2026', body, note)


CSS += '''
.figbox{--r-early:#257de0;--r-analysis:#f47230;--r-studio:#00b894;--r-boards:#6a4ce2}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]) .figbox{--r-early:#338ced;--r-analysis:#e76624;--r-studio:#00a888;--r-boards:#9887ef}}
:root[data-theme="dark"] .figbox{--r-early:#338ced;--r-analysis:#e76624;--r-studio:#00a888;--r-boards:#9887ef}
.figbox .r-early{background:var(--r-early)}.figbox .r-analysis{background:var(--r-analysis)}.figbox .r-studio{background:var(--r-studio)}.figbox .r-boards{background:var(--r-boards)}
.figbox .legend .sw[class*="r-"],.figbox .legend .sw.built,.figbox .legend .sw.played,.figbox .legend .sw[class*="d-"]{border:0;border-radius:2px}
.actfig .cols{position:relative;margin-top:10px;padding-left:34px}
.actfig .plotarea{position:relative;height:240px}
.actfig .gl{position:absolute;left:0;right:0;border-top:1px solid var(--line);height:0}
.actfig .gl span{position:absolute;left:-34px;top:-8px;width:28px;text-align:right;font:500 12px var(--display);color:var(--soft);font-variant-numeric:tabular-nums}
.actfig .colrow{position:absolute;inset:0;display:flex;align-items:flex-end;gap:2px}
.actfig .col{flex:1 1 0;min-width:0;max-width:24px;height:100%;display:flex;flex-direction:column-reverse;gap:1px;cursor:default;outline:none}
.actfig .col:hover,.actfig .col.on{background:color-mix(in srgb,var(--soft) 14%,transparent)}
.actfig .seg{display:block;flex:none;min-height:1px}
.actfig .col .seg:last-child{border-radius:2px 2px 0 0}
.actfig .xax{position:relative;height:34px;margin-top:4px}
.actfig .xax span{position:absolute;transform:translateX(-50%);font:500 12px/1.25 var(--display);color:var(--soft);text-align:center;white-space:nowrap}
.actfig .xax b{display:block;color:var(--ink)}
.figbox .tipbox{position:absolute;z-index:3;pointer-events:none;background:var(--paper);border:1px solid var(--line);padding:8px 10px;font:500 13px/1.45 var(--display);color:var(--ink);box-shadow:0 2px 10px rgba(0,0,0,.12);white-space:nowrap}
.figbox .tipbox .d{color:var(--soft);font-size:12px}.figbox .tipbox i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px}
.figbox .hbars{display:grid;gap:7px;margin-top:10px}
.figbox .hrow{display:grid;grid-template-columns:minmax(96px,190px) minmax(0,1fr) minmax(64px,auto);gap:10px;align-items:center}
.figbox .hl{font:500 13px/1.25 var(--display);color:var(--ink)}
.figbox .hv{font:500 13px var(--display);color:var(--soft);font-variant-numeric:tabular-nums;white-space:nowrap}.figbox .hv b{color:var(--ink)}
.figbox .ht{position:relative;height:16px}
.figbox .hb{position:absolute;left:0;top:0;height:100%;border-radius:0 4px 4px 0}
.figbox .built{background:color-mix(in srgb,var(--k-wool) 32%,var(--sheet))}.figbox .played{background:var(--k-wool)}
.figbox .dur .dmode{margin:10px 0 0}
.figbox .rng{height:18px;border-left:1px solid var(--line)}
.figbox .iqr{position:absolute;top:5px;height:8px;border-radius:4px;opacity:.38}
.figbox .med{position:absolute;top:2px;width:14px;height:14px;margin-left:-7px;border-radius:50%;border:2px solid var(--sheet)}
.figbox .d-studio{background:var(--k-spawn)}.figbox .d-people{background:var(--k-wool)}
.figbox .dotkey{display:inline-block;width:12px;height:12px;border-radius:50%;background:var(--soft);vertical-align:-1px;margin-right:6px}
.figbox .dax{position:relative;height:18px;border-top:1px solid var(--line)}
.figbox .dax span{position:absolute;top:3px;transform:translateX(-50%);font:500 12px var(--display);color:var(--soft);white-space:nowrap}
.figbox .dax span:first-child{transform:none}
@media(max-width:560px){.figbox .hrow{grid-template-columns:1fr;gap:3px}.figbox .hv{order:3}.actfig .plotarea{height:190px}}
'''

JS = r'''
(function () {
  document.querySelectorAll('.actfig .cols').forEach(function (root) {
    var names = JSON.parse(root.dataset.names), keys = JSON.parse(root.dataset.keys), tip = null, on = null;
    function hide() { if (tip && tip.parentNode) tip.parentNode.removeChild(tip); if (on) on.classList.remove('on'); on = null; }
    function show(col) {
      var d = JSON.parse(col.dataset.tip); if (on) on.classList.remove('on'); on = col; col.classList.add('on');
      if (!tip) { tip = document.createElement('div'); tip.className = 'tipbox'; }
      tip.textContent = ''; var h = document.createElement('div'); h.className = 'd'; h.textContent = d.t; tip.appendChild(h);
      var t = document.createElement('div'), b = document.createElement('b'); b.textContent = d.s; t.appendChild(b); t.appendChild(document.createTextNode(d.s === 1 ? ' commit' : ' commits')); tip.appendChild(t);
      d.v.forEach(function (v, i) { if (!v) return; var r = document.createElement('div'), k = document.createElement('i'), n = document.createElement('b'); k.className = 'r-' + keys[i]; n.textContent = v; r.appendChild(k); r.appendChild(n); r.appendChild(document.createTextNode(' ' + names[i])); tip.appendChild(r); });
      root.appendChild(tip);
      var rr = root.getBoundingClientRect(), cr = col.getBoundingClientRect(), x = cr.left - rr.left + cr.width + 8; if (x + tip.offsetWidth > rr.width) x = cr.left - rr.left - tip.offsetWidth - 8; if (x < 0) x = 0;
      tip.style.left = x + 'px'; tip.style.top = '4px';
    }
    root.addEventListener('pointermove', function (ev) { var c = ev.target.closest('.col'); if (c) show(c); });
    root.addEventListener('pointerdown', function (ev) { var c = ev.target.closest('.col'); if (c) show(c); });
    root.addEventListener('pointerleave', hide);
  });
})();
'''


# ---- chapter 14: who decided each part of a map, and what carried it out ----
CATS = [('1', 'Made by hand'), ('2', "A person's design, an algorithm's detail"), ('3', "A person's drawing, a model's pen"),
        ('4', "An algorithm's layout, a model's numbers"), ('5', 'A model designs inside the studio, a person rules'),
        ('6a', "A model's own script, inside rockymine's tools"), ('6b', "A model's own tools")]
DECISIONS = [('concept', 'Idea'), ('layout', 'Layout'), ('terrain', 'Terrain'), ('colour', 'Colour'), ('structures', 'Buildings'), ('xml', 'Objectives, XML'), ('finishing', 'Finishing')]
WHO = {'P': 'person', 'M': 'model', 'A': 'algorithm'}
EXE = {'st': 'studio', 'br': 'browser', 'ms': 'script', 'ha': 'hands'}


def who_decided():
    p = FIG + 'who-decided/matrix.json'
    if not os.path.isfile(p): return ''
    d = json.load(open(p))
    maps = d['maps']
    head = ''.join(f'<th scope="col">{e(lbl)}</th>' for _, lbl in DECISIONS)
    body = ''
    tally = {'P': 0, 'M': 0, 'A': 0}
    for cat, cname in CATS:
        rows = [m for m in maps if str(m.get('category', '')).strip().lower() == cat]
        if not rows: continue
        body += f'<tr class="grp"><th colspan="{len(DECISIONS) + 1}" scope="colgroup">{e(cname)}</th></tr>'
        for m in rows:
            tds = ''
            for key, lbl in DECISIONS:
                c = m['cells'].get(key, {})
                who = [w for w in c.get('deciders', []) if w in WHO]
                exe = [x for x in c.get('executors', []) if x in EXE]
                tip = e(f'{lbl}: {c.get("text", "")}')
                if c.get('none'):
                    inner = '<span class="wd-none" aria-label="no such step">–</span>'
                elif not who:
                    inner = '<span class="wd-unk" aria-label="not on record">?</span>'
                else:
                    for w in who: tally[w] += 1 / len(who)
                    parts = ''.join(f'<i class="wd-{w}">{w}</i>' for w in who)
                    q = '<span class="wd-q" aria-label="partly not on record">?</span>' if c.get('unknown') else ''
                    inner = f'<span class="wd-bar" aria-label="{e(", then ".join(WHO[w] for w in who))}">{parts}</span>{q}'
                ex = f'<span class="wd-ex">{e(" · ".join(EXE[x] for x in exe))}</span>' if exe else '<span class="wd-ex">&nbsp;</span>'
                tds += f'<td title="{tip}">{inner}{ex}</td>'
            fix = lambda t: (t or '').replace("the author's", "rockymine's").replace("The author's", "rockymine's").replace("Author's", "rockymine's").replace('the author', 'rockymine').replace('The author', 'rockymine')
            name = 'The fire-and-ice map' if m['name'].lower().startswith("author's fire-and-ice") else fix(m['name'])
            note = f'<small>{e(m.get("date", ""))}{" · " if m.get("date") and m.get("note") else ""}{e(fix(m.get("note", "")))}</small>'
            body += f'<tr><th scope="row">{e(name)}{note}</th>{tds}</tr>'
    legend = ('<span><i class="wd-key wd-P">P</i>A person decided</span><span><i class="wd-key wd-M">M</i>A model decided</span>'
              '<span><i class="wd-key wd-A">A</i>An algorithm filled it in, from a seed or defaults</span>'
              '<span><i class="wd-key wd-two"><i class="wd-M">M</i><i class="wd-P">P</i></i>First one, then the other</span>'
              '<span><b class="wd-unk">?</b>Not on record</span><span><b class="wd-none">–</b>No such step</span>')
    total = sum(tally.values())
    share = {k: round(100 * v / total) for k, v in tally.items()} if total else {}
    table = f'<div class="scroll"><table class="wd"><thead><tr><th scope="col">Map</th>{head}</tr></thead><tbody>{body}</tbody></table></div>'
    note = ('Each map is split into seven decisions, and each cell says who decided that part. Under it stands what carried the decision out: '
            '<b>studio</b>, the studio working by fixed rules; <b>browser</b>, a person drawing in the studio\'s editor; <b>script</b>, a program the model wrote; <b>hands</b>, a person building in the game. '
            'The two are kept apart because the studio carries out almost everything and decides nothing: a part is the model\'s only where the record shows the model choosing its content, '
            'and the person\'s where a person stated it and a model merely wrote it down. '
            f'Across all {len(maps)} rows a person decided {share.get("P", 0)} per cent of the parts on record, a model {share.get("M", 0)} and an algorithm {share.get("A", 0)}. '
            'Hold the pointer over a cell for what the record says about it.')
    return box('Who decided what', 'Seven decisions in each of the maps of the story, from made by hand to a model\'s own tools', f'<div class="legend wdleg">{legend}</div>{table}', note, 'wdfig')


CSS += '''
.figbox{--w-P:var(--k-wool);--w-M:var(--k-spawn);--w-A:var(--k-frontline);--chip-ink:#0f151e}
.wd{width:100%;min-width:760px;border-collapse:separate;border-spacing:0;font:500 13px/1.3 var(--display)}
.wd thead th{position:static;text-align:left;font:600 11px/1.25 var(--display);letter-spacing:.05em;text-transform:uppercase;color:var(--soft);padding:6px 6px 8px 0;border-bottom:2px solid var(--ink);vertical-align:bottom}
.wd tbody th[scope=row]{text-align:left;font:600 13.5px/1.25 var(--display);color:var(--ink);padding:7px 12px 7px 0;border-bottom:1px solid var(--line);vertical-align:top;min-width:170px;max-width:240px}
.wd tbody th[scope=row],.wd tbody th small{text-transform:none;letter-spacing:0}
.wd tbody th small{display:block;font:400 12px/1.3 var(--display);color:var(--soft);margin-top:2px}
.wd td{padding:7px 6px 6px 0;border-bottom:1px solid var(--line);vertical-align:top;min-width:74px}
.wd .grp th{font:700 12px/1.2 var(--display);letter-spacing:.06em;text-transform:uppercase;color:var(--ink);background:var(--paper);padding:9px 8px 7px;border-bottom:1px solid var(--line);text-align:left}
.wd-bar{display:inline-flex;gap:2px;vertical-align:top}
.wd-bar i,.wd-key{display:inline-block;min-width:24px;height:20px;padding:0 5px;border-radius:3px;font:700 12px/20px var(--display);font-style:normal;text-align:center;color:var(--chip-ink)}
.wd-P{background:var(--w-P)}.wd-M{background:var(--w-M)}.wd-A{background:var(--w-A)}
.wd-unk,.wd-none{display:inline-block;min-width:24px;height:20px;border-radius:3px;font:700 12px/18px var(--display);text-align:center;color:var(--soft);border:1px solid var(--line)}
.wd-none{border-color:transparent}
.wd-q{margin-left:3px;font:700 12px var(--display);color:var(--soft)}
.wd-ex{display:block;font:500 11px/1.3 var(--display);color:var(--soft);margin-top:3px;white-space:nowrap}
.wdleg span{display:inline-flex;align-items:center;gap:7px}
.wdleg .wd-key{margin:0}.wdleg .wd-two{display:inline-flex;gap:2px;padding:0;background:none;min-width:0}.wdleg .wd-two i{display:inline-block;min-width:22px;height:20px;border-radius:3px;font:700 12px/20px var(--display);font-style:normal;text-align:center;color:var(--chip-ink)}
.wdleg b{font-weight:700}
'''
