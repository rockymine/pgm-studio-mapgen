"""The four paint rules most themes are made of: fill, wall, surface and rim, a later one over an earlier one."""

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
