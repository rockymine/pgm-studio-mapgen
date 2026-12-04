"""The stepwise lofted method: terrain made the way the author lofted Alpine Mining II by hand, a board as data.

    from pgmvox.ground import stepwise
    built = stepwise.build("boards/design16.json")
    for name, a, marks, stage in built.shots: ...

The steps, in order, each in its own module:

    sym             the board's symmetry (half, mirror_z, mirror_x, cw) and gap, through `plan.raster.Symmetry`
    road        1   the main path and its branches, joined with their images on a symmetric board; the middle
    flats       2   flat areas as lofted fabrics, the middle, cave mouth faces; the places' markers
    first_pass  3-4 two-click lofts from the path's edge, seated against the flat areas
    mesh        5-7 crest lines; mesh points and fill, eased round basins; single blocks evened (7a)
    landforms   6   the studio's Ridges, Hills, Buttes and Spires (`ground.landform.change`) as mesh points
    caves       7b  cover points, carving with air boulders, the cave and mouth checks
    boxes       2-7c held boxes (`volume.held.HeldBox`): laid with the flats, covered by the mesh, opened
    spaces      2-7e held spaces under the ground (`volume.held.HeldSpace`): halls, lanes, stairs; the closure
    section         an underground section drawn as its floor, the void, bands, roof and lips derived from it
    rocks       7d  the Arceon boulder brush (`pgmvox.ground.arceon.rock`), kept apart
    finish      8   water in closed basins; secondary paths painted on
    checks          steps of 2+ and 4+, slim strips, the seam, the path's turns
    maps            the height-line map of a step

Every block carries the stage that placed it (`STAGES`, a wool colour each). A board file's format is described in
the DTM study's `boards/README.md`.
"""
from .board import RELIEF, STAGE_ID, STAGES, TUNING, blocks_of, load, stage_of  # noqa: F401
from .build import STEPS, Built, build, closing_lines, whole  # noqa: F401
