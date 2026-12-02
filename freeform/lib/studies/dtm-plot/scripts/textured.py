"""Pictures with the game's own textures: the studio's renderer (EyeScene, through pgmvox's `render_world.cs`).

    from textured import shoot
    shoot(volume_codes, blocks, out_dir, name, marks=[(points, (35, colour)), ...])

The local pgm-studio checkout is on a branch without the renderer, so the script is pointed at a copy of the studio's
`main` unpacked into the session's scratch folder (`STUDIO`), and the textures come from the 1.8.9 client (`JAR`).
Each call writes the board as a build directory (volume.bin) and draws three pictures: from straight above, and
obliques from the south-east and the north-west.
"""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import tempfile

import numpy as np

STUDIO = os.environ.get("PGM_STUDIO_MAIN", os.path.join(os.environ.get("TEMP", ""), "claude", "609ba36be61349f6",
                                                         "2f71a718-997c-4e34-8d2f-b26847c09408", "scratchpad",
                                                         "pgm-studio-main"))
JAR = os.path.join(os.environ.get("APPDATA", ""), ".minecraft", "versions", "1.8.9", "1.8.9.jar")
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "..", "..", "pgmvox", "data", "render_world.cs")


def _script():
    src = open(SCRIPT, encoding="utf8").read()
    proj = os.path.join(STUDIO, "src", "PgmStudio.Minecraft", "PgmStudio.Minecraft.csproj").replace("\\", "/")
    src = src.replace("/home/user/pgm-studio/src/PgmStudio.Minecraft/PgmStudio.Minecraft.csproj", proj)
    d = os.path.join(tempfile.gettempdir(), "render_world_local")
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, "render_world.cs")
    open(path, "w", encoding="utf8").write(src)
    return path


def shoot(a, blocks, x0, z0, out_dir, name, marks=(), shots=None, w=1800, h=1100, grass_top=True):
    """a: material codes (nx, ny, nz); blocks: code -> (id, data). marks: [(points (x, y, z), (id, data))] set into
    the board first. Writes <out_dir>/<name>-top.png and <name>-view.png."""
    from pgmvox import World
    nx, ny, nz = a.shape
    wd = World(x0, z0, nx, nz, sy=ny)
    for code, (bid, d) in blocks.items():
        sel = a == code
        wd.ids[sel] = bid
        wd.dat[sel] = d
    wd.ids[:, 0, :] = 7
    if grass_top:                                            # the top of the terrain in grass, so light shows slopes
        solid = wd.ids != 0
        top = np.where(solid.any(axis=1), ny - 1 - np.argmax(solid[:, ::-1, :], axis=1), -1)
        ii, kk = np.nonzero(top > 0)
        tt = top[ii, kk]
        stone = wd.ids[ii, tt, kk] == 1
        wd.ids[ii[stone], tt[stone], kk[stone]] = 2
        wd.dat[ii[stone], tt[stone], kk[stone]] = 0
    for pts, (bid, d) in marks:
        for x, y, z in pts:
            i, yy, k = int(math.floor(x)) - x0, int(round(y)), int(math.floor(z)) - z0
            if 0 <= i < nx and 0 < yy < ny and 0 <= k < nz:
                wd.ids[i, yy, k] = bid
                wd.dat[i, yy, k] = d
    build = tempfile.mkdtemp(prefix="tex-")
    wd.save(build, name, (x0, 10, z0))
    ymax = int(np.nonzero((wd.ids != 0).any(axis=(0, 2)))[0].max()) + 1
    box = [x0, 0, z0, x0 + nx - 1, ymax, z0 + nz - 1]           # just above the highest block: the eye comes close
    os.makedirs(out_dir, exist_ok=True)
    shots = shots or [
        dict(out=os.path.join(out_dir, f"{name}-top.png"), box=box, yaw=90, pitch=89, fov=19, w=w, h=h),
        dict(out=os.path.join(out_dir, f"{name}-view-se.png"), box=box, yaw=135, pitch=38, fov=23, w=w, h=h),
        dict(out=os.path.join(out_dir, f"{name}-view-nw.png"), box=box, yaw=315, pitch=38, fov=23, w=w, h=h),
    ]
    sj = os.path.join(build, "shots.json")
    json.dump(shots, open(sj, "w"))
    r = subprocess.run(["dotnet", "run", _script(), "--", build, JAR, sj], capture_output=True, text=True,
                       cwd=tempfile.gettempdir())
    shutil.rmtree(build, ignore_errors=True)
    if r.returncode != 0:
        raise RuntimeError(r.stdout[-2000:] + r.stderr[-2000:])
    from pgmvox.read.render import trim
    for s_ in shots:                                         # the sky trimmed off
        trim(s_["out"], pad=12)
    return [s["out"] for s in shots]


def shoot_blocks(ids, dat, x0, z0, out_dir, name, shots=None, w=1800, h=1100):
    """As shoot, from world blocks already chosen (ids, data arrays), nothing added."""
    from pgmvox import World
    nx, ny, nz = ids.shape
    wd = World(x0, z0, nx, nz, sy=ny)
    wd.ids[:] = ids
    wd.dat[:] = dat
    build = tempfile.mkdtemp(prefix="tex-")
    wd.save(build, name, (x0, 10, z0))
    ymax = int(np.nonzero((wd.ids != 0).any(axis=(0, 2)))[0].max()) + 1
    box = [x0, 0, z0, x0 + nx - 1, ymax, z0 + nz - 1]
    os.makedirs(out_dir, exist_ok=True)
    shots = shots or [
        dict(out=os.path.join(out_dir, f"{name}-top.png"), box=box, yaw=90, pitch=89, fov=19, w=w, h=h),
        dict(out=os.path.join(out_dir, f"{name}-view-se.png"), box=box, yaw=135, pitch=38, fov=23, w=w, h=h),
        dict(out=os.path.join(out_dir, f"{name}-view-nw.png"), box=box, yaw=315, pitch=38, fov=23, w=w, h=h),
    ]
    sj = os.path.join(build, "shots.json")
    json.dump(shots, open(sj, "w"))
    r = subprocess.run(["dotnet", "run", _script(), "--", build, JAR, sj], capture_output=True, text=True,
                       cwd=tempfile.gettempdir())
    shutil.rmtree(build, ignore_errors=True)
    if r.returncode != 0:
        raise RuntimeError(r.stdout[-2000:] + r.stderr[-2000:])
    from pgmvox.read.render import trim
    for s_ in shots:
        trim(s_["out"], pad=12)
    return [s_["out"] for s_ in shots]
