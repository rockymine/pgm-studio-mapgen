#!/usr/bin/env python3
# The output chart for chapter 7: maps added in 2026, people against models, as cumulative step lines.
import csv, datetime, html, json, os

e = html.escape
SERIES = [  # fixed order = fixed colour slot; the class names of maps-2026.csv fold into three series
    ('people', 'Maps by people', ('person', 'person_with_studio'), 'people'),
    ('studio', 'Boards built by models in the studio', ('studio_board',), 'studio'),
    ('other', 'Other maps crediting a model', ('model_other',), 'other'),
]
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def build(csv_path, start='2025-01-01', end='2026-11-28'):
    if not os.path.isfile(csv_path):
        return ''
    d0, d1 = datetime.date.fromisoformat(start), datetime.date.fromisoformat(end)
    n = (d1 - d0).days + 1
    rows = list(csv.DictReader(open(csv_path, newline='')))
    daily = {k: [0] * n for k, _, _, _ in SERIES}
    played = {k: [0, 0] for k, _, _, _ in SERIES}   # [played, counted] among maps added from June 2026, when the match records begin
    folded = old = probes = undated = 0
    june = (datetime.date(2026, 6, 1) - d0).days
    for r in rows:
        try:
            i = (datetime.date.fromisoformat(r['date_added'][:10]) - d0).days
        except ValueError:
            continue
        if not 0 <= i < n:
            continue
        cls, created = r['class'], (r.get('created') or '').strip()
        if cls in ('person', 'person_with_studio'):
            if created and created[:4] < start[:4]:
                old += 1; continue            # an older map re-added to a repository is not output of the window
            if not created: undated += 1
        if cls == 'studio_board' and (r.get('note') or '').startswith('test or probe world'):
            probes += 1; continue
        for k, _, classes, _ in SERIES:
            if cls in classes:
                daily[k][i] += 1
                if i >= june:
                    played[k][1] += 1
                    if r.get('played', '').strip().lower() == 'yes': played[k][0] += 1
                if cls == 'person_with_studio': folded += 1
    cum = {}
    for k in daily:
        t, out = 0, []
        for v in daily[k]:
            t += v; out.append(t)
        cum[k] = out
    # month rows for the table view
    table = ''
    y, m = d0.year, d0.month
    while datetime.date(y, m, 1) <= d1:
        nxt = datetime.date(y + (m == 12), m % 12 + 1, 1)
        last = nxt - datetime.timedelta(days=1)
        i0 = (datetime.date(y, m, 1) - d0).days; i1 = min((last - d0).days, n - 1)
        cells = ''.join(f'<td>{sum(daily[k][i0:i1 + 1])}</td><td>{cum[k][i1]}</td>' for k, _, _, _ in SERIES)
        table += f'<tr><th scope="row">{MONTHS[m - 1]} {y}{"*" if last > d1 else ""}</th>{cells}</tr>'
        y, m = nxt.year, nxt.month
    head = ''.join(f'<th colspan="2">{e(name)}</th>' for _, name, _, _ in SERIES)
    sub = '<th>added</th><th>total</th>' * len(SERIES)
    data = {'start': start, 'n': n, 'series': [{'key': k, 'name': name, 'short': short, 'cum': cum[k]} for k, name, _, short in SERIES]}
    totals = {k: cum[k][-1] for k in cum}
    legend = ''.join(f'<span><i class="key k-{k}"></i>{e(name)}</span>' for k, name, _, _ in SERIES)
    note = (f'Counted by the day a map first appears in its repository: the two public map repositories for people\'s maps and '
            f'for maps that credit a model, the boards repository for the studio\'s boards. A person\'s map counts where its own '
            f'creation date is {start[:4]} or later, or is not stated ({undated}); {old} older maps that were re-added are left out. '
            f'{folded} of the people\'s maps had the studio or a model write a part, such as the XML. '
            f'{probes} test and probe worlds are left out of the studio\'s boards. '
            f'The server\'s match records used here begin in June 2026. Of the maps added since then, played on the public servers at least once: '
            f'{played["studio"][0]} of {played["studio"][1]} studio boards, {played["people"][0]} of {played["people"][1]} maps by people, '
            f'{played["other"][0]} of {played["other"][1]} other maps crediting a model. Boards played only in private tests do not show here.')
    build.facts = {'totals': totals, 'played': played, 'old': old, 'probes': probes, 'undated': undated, 'folded': folded,
                   'by_year': {k: {y: cum[k][min(n - 1, (datetime.date(y, 12, 31) - d0).days)] - (cum[k][(datetime.date(y, 1, 1) - d0).days - 1] if y > d0.year else 0) for y in (2025, 2026)} for k in cum}}
    return f'''<figure class="viz-root" id="outputChart">
<figcaption><b>Maps added, people and models</b><span>Running totals, 1 January 2025 to 28 November 2026</span></figcaption>
<div class="legend">{legend}</div>
<div class="plot" id="outPlot" tabindex="0" role="img" aria-label="Line chart of running totals of maps added from January 2025 to November 2026: {totals["people"]} by people, {totals["studio"]} boards built by models in the studio, {totals["other"]} other maps crediting a model. The table below holds the monthly figures."></div>
<p class="vnote">{note}</p>
<details><summary>The figures by month</summary><div class="scroll"><table class="vtable"><thead><tr><th rowspan="2">Month</th>{head}</tr><tr>{sub}</tr></thead><tbody>{table}</tbody></table></div><p class="vnote">* November 2026 runs to the 28th.</p></details>
<script type="application/json" id="outData">{json.dumps(data, separators=(",", ":"))}</script>
</figure>'''


CSS = '''
/* chart: categorical slots 1-3 of the validated default palette, stepped per theme */
.viz-root{--s-people:#257de0;--s-studio:#f47230;--s-other:#00b894;margin:1.8em 0;padding:16px 16px 12px;background:var(--sheet);border:1px solid var(--line);max-width:none;font-family:var(--display)}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]) .viz-root{--s-people:#338ced;--s-studio:#e76624;--s-other:#00a888}}
:root[data-theme="dark"] .viz-root{--s-people:#338ced;--s-studio:#e76624;--s-other:#00a888}
.viz-root figcaption{margin:0 0 8px;color:var(--ink)}
.viz-root figcaption b{display:block;font:700 17px/1.25 var(--display);font-stretch:112%}
.viz-root figcaption span{font:400 13px var(--display);color:var(--soft)}
.viz-root .legend{display:flex;flex-wrap:wrap;gap:4px 18px;font:500 13px var(--display);color:var(--ink);margin-bottom:6px}
.viz-root .key{display:inline-block;width:16px;height:0;border-top:3px solid;border-radius:2px;vertical-align:.28em;margin-right:6px}
.viz-root .k-people{border-top-color:var(--s-people)}.viz-root .k-studio{border-top-color:var(--s-studio)}.viz-root .k-other{border-top-color:var(--s-other)}
.viz-root .plot{position:relative;width:100%;outline-offset:3px}
.viz-root .plot svg{display:block;width:100%;height:auto;overflow:visible}
.viz-root .grid line{stroke:var(--line);stroke-width:1}
.viz-root .axis text,.viz-root .endlab text{font:500 12px var(--display);fill:var(--soft);font-variant-numeric:tabular-nums}
.viz-root .axis .yr{font-weight:700;fill:var(--ink)}
.viz-root .endlab .val{font-weight:700;fill:var(--ink);font-size:13px}
.viz-root .endlab line{stroke:var(--soft);stroke-width:1}
.viz-root .ser{fill:none;stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.viz-root .dot{stroke:var(--sheet);stroke-width:2}
.viz-root .cross{stroke:var(--soft);stroke-width:1}
.viz-root .tip{position:absolute;top:0;left:0;pointer-events:none;background:var(--paper);border:1px solid var(--line);padding:8px 10px;font:500 13px/1.45 var(--display);color:var(--ink);min-width:150px;box-shadow:0 2px 10px rgba(0,0,0,.12)}
.viz-root .tip b{font-variant-numeric:tabular-nums}
.viz-root .tip .d{color:var(--soft);font-size:12px;margin-bottom:2px}
.viz-root .tip div{white-space:nowrap}
.viz-root .vnote{font:400 13px/1.5 var(--display);color:var(--soft);margin:10px 0 0;max-width:78ch}
.viz-root details{margin-top:10px;font:500 13px var(--display)} .viz-root summary{cursor:pointer;color:var(--ink)}
.vtable{font-variant-numeric:tabular-nums;margin-top:8px}.vtable td,.vtable th{text-align:right;padding:5px 10px 5px 0}.vtable th[scope=row],.vtable thead th:first-child{text-align:left}.vtable thead th[colspan]{text-align:center;border-bottom:1px solid var(--line)}
'''

JS = r'''
(function () {
  var holder = document.getElementById('outPlot'), src = document.getElementById('outData');
  if (!holder || !src) return;
  var D = JSON.parse(src.textContent), NS = 'http://www.w3.org/2000/svg', MON = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  var start = new Date(D.start + 'T00:00:00Z'), n = D.n, tip = null, lastW = 0;
  function el(name, attrs, parent) { var x = document.createElementNS(NS, name); for (var k in attrs) x.setAttribute(k, attrs[k]); if (parent) parent.appendChild(x); return x; }
  function dateOf(i) { var d = new Date(start.getTime() + i * 864e5); return d.getUTCDate() + ' ' + MON[d.getUTCMonth()] + ' ' + d.getUTCFullYear(); }
  function draw() {
    var W = holder.clientWidth; if (!W || W === lastW) return; lastW = W;
    var narrow = W < 520, H = narrow ? 260 : 340, m = { l: 34, r: narrow ? 44 : 104, t: 10, b: 40 };
    var max = 0; D.series.forEach(function (s) { max = Math.max(max, s.cum[n - 1]); });
    var step = max > 200 ? 50 : max > 80 ? 25 : max > 40 ? 10 : 5, top = Math.ceil(max / step) * step || step;
    var X = function (i) { return m.l + (W - m.l - m.r) * i / (n - 1); }, Y = function (v) { return m.t + (H - m.t - m.b) * (1 - v / top); };
    holder.textContent = '';
    var svg = el('svg', { viewBox: '0 0 ' + W + ' ' + H, width: W, height: H, 'aria-hidden': 'true' }, holder);
    var g = el('g', { class: 'grid' }, svg), ax = el('g', { class: 'axis' }, svg);
    for (var v = 0; v <= top; v += step) { el('line', { x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v) }, g); el('text', { x: m.l - 6, y: Y(v) + 4, 'text-anchor': 'end' }, ax).textContent = v; }
    var y0 = start.getUTCFullYear(), every = narrow ? 6 : 3;
    for (var mo = 0; mo < 60; mo++) { var t = Date.UTC(y0, mo, 1), i = Math.round((t - start.getTime()) / 864e5); if (i > n - 1) break; if (i < 0 || mo % every) continue; var anchor = i === 0 ? 'start' : 'middle'; el('line', { x1: X(i), x2: X(i), y1: H - m.b, y2: H - m.b + 4 }, g); el('text', { x: X(i), y: H - m.b + 17, 'text-anchor': anchor }, ax).textContent = MON[mo % 12]; if (mo % 12 === 0) el('text', { x: X(i), y: H - m.b + 32, 'text-anchor': anchor, class: 'yr' }, ax).textContent = y0 + Math.floor(mo / 12); }
    D.series.forEach(function (s) {
      var d = 'M' + X(0) + ' ' + Y(s.cum[0]);
      for (var i = 1; i < n; i++) if (s.cum[i] !== s.cum[i - 1]) d += 'H' + X(i) + 'V' + Y(s.cum[i]);
      d += 'H' + X(n - 1);
      el('path', { d: d, class: 'ser', stroke: 'var(--s-' + s.key + ')' }, svg);
    });
    // end markers and value labels; labels keep 15px apart and take a leader when moved
    var ends = D.series.map(function (s) { return { s: s, y: Y(s.cum[n - 1]) }; }).sort(function (a, b) { return a.y - b.y; });
    ends.forEach(function (e, k) { e.ly = e.y; if (k && e.ly - ends[k - 1].ly < 15) e.ly = ends[k - 1].ly + 15; });
    var lab = el('g', { class: 'endlab' }, svg);
    ends.forEach(function (e) {
      el('circle', { cx: X(n - 1), cy: e.y, r: 4.5, class: 'dot', fill: 'var(--s-' + e.s.key + ')' }, svg);
      if (Math.abs(e.ly - e.y) > 1) el('line', { x1: X(n - 1) + 6, y1: e.y, x2: X(n - 1) + 11, y2: e.ly - 4 }, lab);
      var t = el('text', { x: X(n - 1) + 13, y: e.ly + 4 }, lab), tv = el('tspan', { class: 'val' }, t); tv.textContent = e.s.cum[n - 1]; if (!narrow) el('tspan', { dx: 5 }, t).textContent = e.s.short;
    });
    var cross = el('line', { class: 'cross', y1: m.t, y2: H - m.b, visibility: 'hidden' }, svg), marks = D.series.map(function (s) { return el('circle', { r: 4, class: 'dot', fill: 'var(--s-' + s.key + ')', visibility: 'hidden' }, svg); });
    function show(i) {
      i = Math.max(0, Math.min(n - 1, i)); holder._i = i;
      cross.setAttribute('x1', X(i)); cross.setAttribute('x2', X(i)); cross.setAttribute('visibility', 'visible');
      D.series.forEach(function (s, k) { marks[k].setAttribute('cx', X(i)); marks[k].setAttribute('cy', Y(s.cum[i])); marks[k].setAttribute('visibility', 'visible'); });
      if (!tip) { tip = document.createElement('div'); tip.className = 'tip'; }
      holder.appendChild(tip); tip.textContent = '';
      var d = document.createElement('div'); d.className = 'd'; d.textContent = dateOf(i); tip.appendChild(d);
      D.series.forEach(function (s) { var r = document.createElement('div'), key = document.createElement('i'), b = document.createElement('b'); key.className = 'key k-' + s.key; b.textContent = s.cum[i]; r.appendChild(key); r.appendChild(b); r.appendChild(document.createTextNode(' ' + s.name)); tip.appendChild(r); });
      var tw = tip.offsetWidth, x = X(i) + 12; if (x + tw > W) x = X(i) - 12 - tw; if (x < 0) x = 0;
      tip.style.transform = 'translate(' + x + 'px,' + (m.t + 4) + 'px)';
    }
    function hide() { cross.setAttribute('visibility', 'hidden'); marks.forEach(function (c) { c.setAttribute('visibility', 'hidden'); }); if (tip && tip.parentNode) tip.parentNode.removeChild(tip); }
    function at(ev) { var r = holder.getBoundingClientRect(); show(Math.round((ev.clientX - r.left - m.l) / (W - m.l - m.r) * (n - 1))); }
    holder.onpointermove = at; holder.onpointerdown = at; holder.onpointerleave = hide; holder.onblur = hide;
    holder.onfocus = function () { show(holder._i == null ? n - 1 : holder._i); };
    holder.onkeydown = function (ev) { var k = ev.key, i = holder._i == null ? n - 1 : holder._i; if (k === 'ArrowLeft') show(i - (ev.shiftKey ? 30 : 1)); else if (k === 'ArrowRight') show(i + (ev.shiftKey ? 30 : 1)); else if (k === 'Home') show(0); else if (k === 'End') show(n - 1); else if (k === 'Escape') hide(); else return; ev.preventDefault(); };
  }
  if (window.ResizeObserver) new ResizeObserver(draw).observe(holder);
  window.addEventListener('hashchange', function () { lastW = 0; setTimeout(draw, 0); });
  draw();
})();
'''
