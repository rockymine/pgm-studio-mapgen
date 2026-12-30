"""The paint rules maps share: `theme_rules` (fill, wall, surface, rim), `cave_rules` (dresses a carve), `plant` (one plant on soil)
and `snow_rules` (snow over a course). Put `tools/write` on sys.path to import them."""

# ── theme ─────────────────────────────────────────────────────────────────────────────────────

AIR = {"kind": "blocks", "blocks": ["air"], "side": "beside"}
EDGE = AIR | {"within": 1.5}


def theme_rules(fill, wall, surface, depth, rim=None):
    """A theme of `fill` everywhere, `wall` where air stands beside, and `surface` on the top `depth` courses. `rim`
    is a material for the top course along an edge, which `surface` then leaves out."""
    top = [{"kind": "depth", "to": depth}]
    rules = [{"id": "fill", "material": fill}, {"id": "wall", "material": wall, "masks": [AIR]},
             {"id": "surface", "material": surface, "masks": top + ([EDGE | {"not": True}] if rim else [])}]
    if rim:
        rules.append({"id": "rim", "material": rim, "masks": [{"kind": "depth", "to": 1}, EDGE]})
    return {"paint": rules}


# ── carved caves ──────────────────────────────────────────────────────────────────────────────

def _solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def _mixed(seed, *blocks):
    return {"kind": "cell", "seed": seed, "cellSize": 1, "jitter": 0, "warp": 0, "rise": 1,
            "palette": [_solid(*block) for block in blocks]}


def _drawn(seed, share):
    return {"kind": "cell", "seed": seed, "cellSize": 1, "jitter": 0, "rise": 1, "to": share}


def _blocks(of=None, side=None, within=None, only=None, but=False):
    mask = {"kind": "blocks"}
    if only:
        mask["blocks"] = [only]
    if of:
        mask["of"] = of
    if side:
        mask["side"] = side
    if within:
        mask["within"] = within
    if but:
        mask["not"] = True
    return mask


def cave_rules(*caves):
    """The rules for every carve, or for the carves whose modifier ids are given. They go first in `paint`."""
    rules = []
    for of in caves or ("carve",):
        name = "cave" if of == "carve" else of
        air, inside = _blocks(only="air"), _blocks(of)

        def rule(suffix, material, *masks):
            rules.append({"id": f"{name}-{suffix}", "material": material, "masks": list(masks)})

        rule("ore", _mixed(3, (16,), (16,), (16,), (15,), (15,)),
             _blocks(of, side="around"), _blocks(only="stone"), _drawn(4, .02))
        rule("floor", _mixed(5, (13,), (13,), (1, 5), (82,), (4,)), _blocks(of, side="above", only="air"))
        rule("mushrooms", _mixed(6, (39,), (39,), (39,), (40,), (40,)),
             air, inside, _blocks("ground", side="below"), _blocks("ground", side="above", within=16), _drawn(7, .015))
        rule("stones", _solid(1),
             air, inside, _blocks("ground", side="above"), _blocks("ground", side="below", within=4, but=True), _drawn(8, .04))
        rule("tips", _solid(139), air, inside, _blocks(f"{name}-stones", side="above"))
        rule("short-tips", _solid(139),
             air, inside, _blocks("ground", side="above"), _blocks("ground", side="below", within=3, but=True),
             _drawn(9, .02))
    return rules


# ── plants ────────────────────────────────────────────────────────────────────────────────────

SOIL = ("grass block", "dirt", "coarse dirt", "podzol")


def drawn(seed, to):
    """A share of the columns."""
    return {"kind": "cell", "seed": seed, "to": to}


def clear_of(piece, side="above", within=16):
    """Away from every piece of a kind, or from the path."""
    return {"kind": "blocks", "of": piece, "side": side, "within": within, "not": True}


AIR_ABOVE = {"kind": "blocks", "blocks": ["air"], "side": "above"}


def plant(name, material, outline, *masks, on=SOIL):
    return {"id": name, "material": material, "outline": outline,
            "masks": [{"kind": "blocks", "blocks": ["air"]}, {"kind": "blocks", "blocks": list(on), "side": "below"}, *masks]}


# ── snow ──────────────────────────────────────────────────────────────────────────────────────

def _rule(name, layers, masks, outline):
    rule = {"id": name, "material": {"kind": "solid", "id": 78, "data": min(layers, 8) - 1}, "masks": masks}
    if outline:
        rule["outline"] = outline
    return rule


def snow_rules(layers=1, above=None, name="snow", outline=None, masks=()):
    """The rules for snow `layers` eighths deep on the ground over course `above`, deepest first. They go last in
    `paint`. `outline` keeps them to an area and `masks` adds to where they lay."""
    here = [{"kind": "blocks", "blocks": ["air"]}, {"kind": "blocks", "of": "ground", "side": "below"}]
    if above is not None:
        here.append({"kind": "height", "from": above + 1})
    here.append({"kind": "blocks", "of": "path", "side": "below", "not": True})
    here.append({"kind": "blocks", "of": "ground", "side": "above", "within": 16, "not": True})
    here.extend(masks)
    drifts = [_rule(f"{name}-{word}-steps", layers + more,
                    here + [{"kind": "blocks", "of": "ground", "side": "beside", "within": within}], outline)
              for word, more, within in (("at", 3, 1), ("near", 2, 2), ("by", 1, 3))]
    return drifts + [_rule(name, layers, here, outline)]
