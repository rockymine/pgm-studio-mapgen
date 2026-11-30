#!/usr/bin/env python3
"""Builds the evaluation results page from the files under mapgen-eval/evaluation.

Numbers are computed from the CSVs here, not typed. Usage: python3 build.py
Writes out/index.html (+ out/data/ez2.json and out/img/ when the cut-outs exist).
"""
import csv, collections, datetime, html, json, os, pathlib, shutil

EVAL = pathlib.Path('/home/user/mapgen-eval/evaluation')
HERE = pathlib.Path(__file__).parent
OUT = HERE / 'out'
OUT.mkdir(exist_ok=True)
(OUT / 'data').mkdir(exist_ok=True)
(OUT / 'img').mkdir(exist_ok=True)

e = html.escape


def de(n):
    return f'{n:,}'.replace(',', '.')


# ---------------------------------------------------------------- sweep
rows = list(csv.DictReader(open(EVAL / 'sweep/results.csv')))
CHECKS = [
    ('EZ2', 'Build-Zone erreicht die Insel nicht', 'Void-Streifen unter 10 Blöcken zwischen Küste und Bauregion, über den niemand bauen darf.'),
    ('EZ1', 'Totes Gelände', 'Boden ohne Bauregion darüber und ohne Block auf Höhe 0.'),
    ('TRAV', 'Spawn oder Ziel nicht zu Fuß erreichbar', 'Ein Spawn oder Ziel hängt nicht mit dem Rest zusammen.'),
    ('DC3', 'Obsidian-Monument über 3 Blöcke', 'Zu zerstörende Blöcke, gezählt wie PGM zählt.'),
    ('EZ3', 'Blockregeln verbieten das Zerstören des Ziels', 'Die Regeln der Map lehnen das Abbauen des Zielmaterials ab.'),
    ('EZ4', 'Core kann nicht auslaufen', 'Keine Spalte unter oder neben dem Core nimmt Lava an.'),
    ('OB11', 'Monument-Region enthält ihr Material nicht', 'PGM lädt das Ziel dann mit null Lebenspunkten.'),
    ('PARSE', 'Studio kann die map.xml nicht lesen', 'Ein Ziel-Typ, den das Studio nicht kennt.'),
    ('WOOL', 'Wolle nicht erhältlich', 'Keine Quelle für eine verlangte Wolle.'),
]
sweep = []
for cid, name, what in CHECKS:
    rs = [x for x in rows if x['check'] == cid]
    asked = {(x['mode'], x['map']) for x in rs if x['verdict'] in ('pass', 'fail')}
    failing = {(x['mode'], x['map']) for x in rs if x['verdict'] == 'fail'}
    items = sum(1 for x in rs if x['verdict'] == 'fail')
    sweep.append(dict(id=cid, name=name, what=what, asked=len(asked), failing=len(failing), items=items))
big27 = [x for x in rows if x['check'] == 'BIG27']
big27_maps = len({(x['mode'], x['map']) for x in big27})
not_run = sorted({x['check'] for x in rows if x['verdict'] == 'could-not-run' and x['check'] in ('FINDINGS', 'PREFLIGHT')})


def sweep_table():
    out = ['<div class="scroll"><table class="tbl"><thead><tr><th>Prüfung</th><th class="num">Maps gefragt</th>'
           '<th class="num">mit Fehler</th><th>Anteil</th><th class="num">Fundstellen</th></tr></thead><tbody>']
    for s in sweep:
        share = s['failing'] / s['asked'] if s['asked'] else 0
        out.append(
            f'<tr><td><span class="rule">{s["id"]}</span> <b>{e(s["name"])}</b><div class="sub">{e(s["what"])}</div></td>'
            f'<td class="num">{s["asked"]}</td><td class="num"><b>{s["failing"]}</b></td>'
            f'<td><div class="meter" role="img" aria-label="{share:.0%}"><i style="width:{max(share*100, 0.8 if s["failing"] else 0):.1f}%"></i></div>'
            f'<span class="pct">{share*100:.0f} %</span></td><td class="num">{s["items"]}</td></tr>')
    out.append('</tbody></table></div>')
    return ''.join(out)


def detail(cid, title):
    rs = [x for x in rows if x['check'] == cid and x['verdict'] == 'fail']
    if not rs:
        return ''
    body = ''.join(
        f'<tr><td>{e(x["mode"])}/<b>{e(x["map"])}</b></td><td>{e(x["item"])}</td>'
        f'<td class="mono">{e(x["x"])}</td><td class="mono">{e(x["y"])}</td><td class="mono">{e(x["z"])}</td>'
        f'<td>{e(x["measured"])}</td></tr>' for x in rs)
    return (f'<details class="more"><summary><span class="rule">{cid}</span> {e(title)} · {len(rs)} {'Fundstelle' if len(rs)==1 else 'Fundstellen'} mit Koordinaten</summary>'
            f'<div class="scroll"><table class="tbl small"><thead><tr><th>Map</th><th>Ziel</th><th>x</th><th>y</th><th>z</th><th>gemessen</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div></details>')


# ---------------------------------------------------------------- faults
faults = list(csv.DictReader(open(EVAL / 'faults.csv')))
CLASS_DE = {
    'geometry': 'Geometrie', 'gameplay': 'Gameplay', 'structure': 'Strukturen', 'terrain': 'Gelände',
    'paint': 'Farbe', 'finish': 'Finish', 'process': 'Prozess', 'studio': 'Studio baute still etwas anderes',
    'contract': 'map.xml, Ziele, Kits', 'input': 'Falsche Eingabe'}
by_class = collections.defaultdict(list)
for f in faults:
    by_class[f['class']].append(datetime.date.fromisoformat(f['date']))
classes = sorted(by_class.items(), key=lambda kv: -len(kv[1]))
found = collections.Counter(f['found_by'] for f in faults)
self_rep = sum(1 for f in faults if f['self_report'] == 'yes')


def faults_chart():
    d0, d1 = datetime.date(2026, 7, 1), datetime.date(2026, 12, 1)
    span = (d1 - d0).days
    W, LEFT, RIGHT, ROW, TOP = 860, 232, 52, 30, 26
    PW = W - LEFT - RIGHT
    H = TOP + ROW * len(classes) + 30
    x = lambda d: LEFT + (d - d0).days / span * PW
    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Fehlerfälle je Klasse über die Zeit" class="chart">']
    months = [(7, 'Juli'), (8, 'Aug.'), (9, 'Sept.'), (10, 'Okt.'), (11, 'Nov.')]
    for m, lab in months:
        xm = x(datetime.date(2026, m, 1))
        s.append(f'<line x1="{xm:.1f}" y1="{TOP-8}" x2="{xm:.1f}" y2="{H-26}" class="grid"/>')
        s.append(f'<text x="{xm+4:.1f}" y="{H-10}" class="ax">{lab}</text>')
    s.append(f'<line x1="{x(d1):.1f}" y1="{TOP-8}" x2="{x(d1):.1f}" y2="{H-26}" class="grid"/>')
    for i, (cls, dates) in enumerate(classes):
        y = TOP + i * ROW + ROW / 2
        lo, hi = min(dates), max(dates)
        s.append(f'<text x="{LEFT-12}" y="{y+4:.1f}" text-anchor="end" class="lab">{e(CLASS_DE[cls])}</text>')
        s.append(f'<line x1="{x(lo):.1f}" y1="{y:.1f}" x2="{x(hi):.1f}" y2="{y:.1f}" class="range"/>')
        for d, n in sorted(collections.Counter(dates).items()):
            r = 2.2 + min(n, 16) ** 0.5 * 1.25
            s.append(f'<circle cx="{x(d):.1f}" cy="{y:.1f}" r="{r:.1f}" class="dot"><title>{d.strftime("%d.%m.")}: {n}</title></circle>')
        s.append(f'<text x="{W-RIGHT+12}" y="{y+4:.1f}" class="cnt">{len(dates)}</text>')
    s.append('</svg>')
    return ''.join(s)


# ---------------------------------------------------------------- constraints
cons = list(csv.DictReader(open(EVAL / 'constraints.csv')))
STATUS = [('refused', 'abgelehnt', 's1'), ('fixed-by-construction', 'fest durch Konstruktion', 's2'),
          ('readable', 'lesbar', 's3'), ('prose-with-number', 'Prosa mit Zahl', 's4'), ('prose-judgement', 'Prosa als Urteil', 's5')]
DEC = [('layout', 'Layout'), ('objectives', 'Ziele'), ('structures', 'Strukturen'), ('process', 'Prozess'),
       ('finish', 'Finish'), ('colour-theme', 'Farbe'), ('terrain', 'Gelände'), ('concept', 'Konzept')]
cc = collections.Counter((c['decision'], c['status']) for c in cons)
st_tot = collections.Counter(c['status'] for c in cons)


def cons_chart():
    mx = max(sum(cc[(d, s)] for s, _, _ in STATUS) for d, _ in DEC)
    W, LEFT, RIGHT, ROW, TOP = 860, 110, 48, 30, 6
    PW = W - LEFT - RIGHT
    H = TOP + ROW * len(DEC) + 8
    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Einschränkungen je Entscheidung und Status" class="chart">']
    for i, (d, lab) in enumerate(DEC):
        y = TOP + i * ROW
        s.append(f'<text x="{LEFT-12}" y="{y+ROW/2+4:.1f}" text-anchor="end" class="lab">{lab}</text>')
        x0 = LEFT
        tot = 0
        for st, stlab, cl in STATUS:
            n = cc[(d, st)]
            if not n:
                continue
            w = n / mx * PW
            s.append(f'<rect x="{x0:.1f}" y="{y+5}" width="{max(w-2,1):.1f}" height="{ROW-10}" rx="2" class="{cl}"><title>{lab}, {stlab}: {n}</title></rect>')
            if w > 26:
                s.append(f'<text x="{x0+w/2-1:.1f}" y="{y+ROW/2+4:.1f}" text-anchor="middle" class="inbar {cl}t">{n}</text>')
            x0 += w
            tot += n
        s.append(f'<text x="{x0+8:.1f}" y="{y+ROW/2+4:.1f}" class="cnt">{tot}</text>')
    s.append('</svg>')
    legend = ''.join(f'<span><i class="{cl}"></i>{lab} <b>{st_tot[st]}</b></span>' for st, lab, cl in STATUS)
    return f'<div class="legend">{legend}</div>' + ''.join(s)


# ---------------------------------------------------------------- EZ2 cut-outs (when the agent has made them)
ez_dir = EVAL / 'sweep/ez2-candidates'
ez_cards = []
if (ez_dir / 'candidates.csv').exists():
    by_map = collections.OrderedDict()
    for c in csv.DictReader(open(ez_dir / 'candidates.csv')):
        key = (c.get('mode', ''), c.get('map', ''))
        by_map.setdefault(key, []).append(c)
    for (mode, mp), cs in by_map.items():
        img = None
        for cand in (cs[0].get('picture file') or cs[0].get('picture') or cs[0].get('picture_file') or '',
                     f'img/{mode}-{mp}.jpg'):
            p = ez_dir / cand if cand else None
            if p and p.exists():
                img = p
                break
        if img:
            shutil.copy(img, OUT / 'img' / img.name)

        def num(v):
            try:
                return int(float(v))
            except Exception:
                return 0
        ez_cards.append(dict(
            id=f'{mode}-{mp}', mode=mode, map=mp,
            date=cs[0].get('built') or cs[0].get('build date') or cs[0].get('date') or cs[0].get('build_date') or '',
            builder=cs[0].get('builder/tool') or cs[0].get('builder') or '',
            img=f'img/{img.name}' if img else '',
            columns=sum(num(c.get('columns')) for c in cs),
            patches=[{k: c.get(k, '') for k in c} for c in cs]))
    ez_cards.sort(key=lambda c: -c['columns'])
(OUT / 'data/ez2.json').write_text(json.dumps(ez_cards, ensure_ascii=False))

# ---------------------------------------------------------------- zones on joined land (candidates, one card per flagged map)
zol_dir = EVAL / 'sweep/zone-on-land'
zol_cards = []
if (zol_dir / 'candidates.csv').exists():
    (OUT / 'zol').mkdir(exist_ok=True)
    zmaps = collections.OrderedDict()
    for c in csv.DictReader(open(zol_dir / 'candidates.csv')):
        if c.get('flagged') == 'yes':
            zmaps.setdefault((c['mode'], c['map']), []).append(c)
    KEEP = ['zone', 'verdict', 'x_min', 'x_max', 'z_min', 'z_max', 'area', 'void_share', 'map_landmasses',
            'crossing_len', 'walk_round', 'saving', 'plan_origin']
    for (mode, mp), cs in zmaps.items():
        img = zol_dir / f'img/{mode}-{mp}.jpg'
        if img.exists():
            shutil.copy(img, OUT / 'zol' / img.name)
        on_land = [c for c in cs if c['verdict'] == 'on land']
        zol_cards.append(dict(
            id=f'{mode}-{mp}', mode=mode, map=mp, date=cs[0].get('built', ''), builder=cs[0].get('builder', ''),
            img=f'zol/{img.name}' if img.exists() else '',
            kinds=', '.join(f'{n}× {k}' for k, n in (('auf Land', len(on_land)), ('Abkürzung', len(cs) - len(on_land))) if n),
            rank=(0 if on_land else 1, -max(int(float(c['area'] or 0)) for c in (on_land or cs))),
            patches=[{k: c.get(k, '') for k in KEEP} for c in cs]))
    zol_cards.sort(key=lambda c: c['rank'])
    for c in zol_cards:
        del c['rank']
(OUT / 'data/zol.json').write_text(json.dumps(zol_cards, ensure_ascii=False))
ZOL_TEXT = (HERE / 'zol.html').read_text() if (HERE / 'zol.html').exists() else ''

# ---------------------------------------------------------------- pilot (when the agent has finished)
pilot_readme = EVAL / 'look-judge-pilot/README.md'
PILOT = (HERE / 'pilot.html').read_text() if (HERE / 'pilot.html').exists() else (
    '<p class="pending">Der Test läuft noch. Ein Modell bekommt je zwei Maps als Bilder gezeigt und wählt die bessere; '
    'gemessen wird, ob es dabei so entscheidet, wie du und der Staff über diese Maps schon geurteilt habt. '
    'Dieselben Paare werden für dich zum Selbstentscheiden vorbereitet.</p>')
EZ_TEXT = (HERE / 'ez2.html').read_text() if (HERE / 'ez2.html').exists() else ''

# pairs for the author's own labels: pictures under neutral ids, no names, no key
pairs = []
pd = EVAL / 'look-judge-pilot'
if (pd / 'pairs.csv').exists():
    (OUT / 'look').mkdir(exist_ok=True)
    for r in csv.DictReader(open(pd / 'pairs.csv')):
        def pic(v):
            name = pathlib.Path(v).name
            shutil.copy(pd / v, OUT / 'look' / name)
            return 'look/' + name
        pairs.append(dict(id=r['pair'],
                          A=dict(top=pic(r['A_top']), c1=pic(r['A_corner1']), c2=pic(r['A_corner2'])),
                          B=dict(top=pic(r['B_top']), c1=pic(r['B_corner1']), c2=pic(r['B_corner2']))))
(OUT / 'data/pairs.json').write_text(json.dumps(pairs))

tmpl = (HERE / 'page.tmpl.html').read_text()
subs = {
    'SWEEP_TABLE': sweep_table(),
    'DETAILS': ''.join(detail(c, t) for c, t in [
        ('DC3', 'Obsidian-Monumente über der Grenze'), ('OB11', 'Monumente ohne ihr Material'),
        ('EZ3', 'Ziele, die die Blockregeln schützen'), ('EZ4', 'Cores, die nicht auslaufen können'),
        ('TRAV', 'Nicht erreichbare Spawns und Ziele'), ('PARSE', 'Nicht lesbare Map')]),
    'BIG27_N': str(len(big27)), 'BIG27_MAPS': str(big27_maps),
    'N_FAULTS': str(len(faults)), 'N_SELF': str(self_rep), 'N_OTHER': str(len(faults) - self_rep),
    'FOUND_PERSON': str(found['person']), 'FOUND_READ': str(found['readback']), 'FOUND_GATE': str(found['gate']),
    'FOUND_PIC': str(found['picture']), 'FOUND_PLAY': str(found['playtest'] + found['player']),
    'FAULTS_CHART': faults_chart(), 'CONS_CHART': cons_chart(), 'N_CONS': str(len(cons)),
    'N_READABLE': str(st_tot['readable']), 'N_REFUSED': str(st_tot['refused']),
    'EZ2_MAPS': str(next(s['failing'] for s in sweep if s['id'] == 'EZ2')),
    'EZ_TEXT': EZ_TEXT, 'ZOL_TEXT': ZOL_TEXT, 'PILOT': PILOT,
    'PATTERN': (HERE / 'pattern.html').read_text() if (HERE / 'pattern.html').exists() else '',
}
for k, v in subs.items():
    tmpl = tmpl.replace('{{' + k + '}}', v)
assert '{{' not in tmpl, tmpl[tmpl.index('{{'):][:60]
(OUT / 'index.html').write_text(tmpl)
imgs = sorted(p.name for p in (OUT / 'img').iterdir())
files = sorted(str(p.relative_to(OUT)) for p in OUT.rglob('*') if p.is_file() and p.name != 'index.html' and not p.name.startswith('_'))
(HERE / 'files.json').write_text(json.dumps({f: f for f in files}))
print(f'page {len(tmpl)//1024} KB; files {len(files)}; pairs {len(pairs)}; ez2 cards {len(ez_cards)}; zol cards {len(zol_cards)}; images {len(imgs)}; faults {len(faults)}; constraints {len(cons)}')
for s in sweep:
    print(' ', s['id'], s['asked'], s['failing'], s['items'])
