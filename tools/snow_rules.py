"""The paint rules that lay snow: one layer of the stated depth, deeper beside a step, none under a deck."""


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
