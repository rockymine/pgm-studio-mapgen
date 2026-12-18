"""Words both pilot-C boards are written in: shapes, materials, the studio calls that place play pieces."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import drive  # noqa: E402

STONE = {"kind": "solid", "id": 1, "data": 0}
GRANITE = {"kind": "solid", "id": 1, "data": 1}
DIORITE = {"kind": "solid", "id": 1, "data": 3}
ANDESITE = {"kind": "solid", "id": 1, "data": 5}
COBBLE = {"kind": "solid", "id": 4, "data": 0}
GRASS = {"kind": "solid", "id": 2, "data": 0}
DIRT = {"kind": "solid", "id": 3, "data": 0}
COARSE = {"kind": "solid", "id": 3, "data": 1}
PODZOL = {"kind": "solid", "id": 3, "data": 2}
GRAVEL = {"kind": "solid", "id": 13, "data": 0}
SAND = {"kind": "solid", "id": 12, "data": 0}
SANDSTONE = {"kind": "solid", "id": 24, "data": 0}
BEDROCK = {"kind": "solid", "id": 7, "data": 0}
SPRUCE = {"kind": "solid", "id": 5, "data": 1}
OAK = {"kind": "solid", "id": 5, "data": 0}
STONEBRICK = {"kind": "solid", "id": 98, "data": 0}
MOSSBRICK = {"kind": "solid", "id": 98, "data": 1}
SNOW = {"kind": "solid", "id": 80, "data": 0}
PACKED_ICE = {"kind": "solid", "id": 174, "data": 0}


def cell(seed, size, palette, jitter=60, warp=2, rise=0):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": jitter, "warp": warp, "palette": palette,
            "rise": rise}


def noise(seed, scale, stops, octaves=3):
    return {"kind": "noise", "seed": seed, "scale": scale, "octaves": octaves, "stops": stops, "rise": 0}


def banded(axis, bands, ending="cycle"):
    return {"kind": "banded", "axis": axis, "stack": {"ending": ending, "bands": [
        {"thickness": thickness, "material": material} for thickness, material in bands]}}


def depth_stack(top, under, thickness=3):
    return banded("depth", [(1, top), (thickness - 1, under)])


def theme(fill, wall, surface, rim, depth=3):
    return {"bedrock": {"relative": False, "value": 1}, "fill": fill, "wallEnabled": True,
            "wallOnTerrainFaces": True, "wall": wall,
            "surface": {"enabled": True, "depth": depth, "material": surface},
            "rim": {"enabled": True, "depth": 1, "material": rim}, "rimEdges": "void"}


def rect(id, x0, z0, x1, z1, height, **more):
    return dict(id=id, type="rectangle", operation="add", min_x=x0, min_z=z0, max_x=x1, max_z=z1, floor=0,
                height=height, **more)


def poly(id, vertices, height, kind="polygon", **more):
    return dict(id=id, type=kind, operation="add", vertices=vertices, floor=0, height=height, **more)


def circle(id, cx, cz, radius, height, **more):
    return dict(id=id, type="circle", operation="add", center_x=cx, center_z=cz, radius=radius, floor=0,
                height=height, **more)


def spire(id, cx, cz, radius, floor, height, sunk=2, **more):
    return dict(id=id, type="cylinder", operation="add", center_x=cx, center_z=cz, radius=radius, floor=floor,
                height=height, sunk=sunk, **more)


def box(id, x0, z0, x1, z1, floor, height, **more):
    return dict(id=id, type="box", operation="add", min_x=x0, min_z=z0, max_x=x1, max_z=z1, floor=floor,
                height=height, **more)


def line(points, width):
    return {"kind": "line", "points": points, "width": width}


def ellipse(x, z, rx, rz):
    return {"kind": "ellipse", "at": [x, z], "rx": rx, "rz": rz}


def polygon(points):
    return {"kind": "polygon", "points": points}


def mask(*areas, mirror=True):
    return {"areas": list(areas), "mirror": mirror}


def write(here, slug, name, doc):
    with open(os.path.join(here, f"{slug}.{name}.json"), "w") as handle:
        json.dump(doc, handle, indent=1)


def say(label, reply):
    status, body = reply
    text = json.dumps(body)[:400] if status >= 300 else ""
    print(f"  {label}: {status} {text}")
    return body


def store_and_place(slug, layout, intent, refinement, pieces):
    """Place each play piece through the studio on a scratch map, so every symmetric image is drawn by it, and
    read the intent back: the document the studio holds is what the spec keeps. The scratch map is deleted."""
    scratch = slug + "-scratch"
    drive.call("DELETE", f"/map/{scratch}", fatal=False)
    source = {"layout": layout, "intent": intent, "refinement": refinement}
    answer = say("source", drive.call("PUT", f"/map/{scratch}/source", source, fatal=False))
    if "error" in answer:
        raise SystemExit("the source was refused")
    for body in pieces:
        say(f"piece {body['kind']}", drive.call("POST", f"/map/{scratch}/intent/pieces", body, fatal=False))
    status, held = drive.call("GET", f"/map/{scratch}/intent")
    drive.call("DELETE", f"/map/{scratch}", fatal=False)
    return held
