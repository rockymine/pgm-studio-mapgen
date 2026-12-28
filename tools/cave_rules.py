"""The six paint rules that dress a carved cave: ore in its walls, a gravel floor, mushrooms, and hanging stone."""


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
