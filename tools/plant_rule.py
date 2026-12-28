"""One paint rule that stands a plant: in the air, on soil, where the masks after those let it."""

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
