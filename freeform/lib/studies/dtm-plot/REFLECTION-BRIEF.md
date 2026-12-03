# Reflection brief: the stepwise lofted terrain, looked back on and made ready

**You are the lead of a 3 to 5 hour session, and you may hand work to at most two helper agents.** Take your time.
The author (rockymine) is not available during the run; everything you need from them is written here. You work in
the cloud on branch `claude/dtm-landscape-study`; make a branch of your own from it and push your work there. Do not
merge into `main`, and do not write to the deployed studio at pgmstudio.de.

**Read this whole brief, then `STEPWISE.md`, `AMII-MAKING-OF.md` and `NIGHT-BRIEF.md` in this folder.** They are the
method's origin. The scripts that carry it are in `scripts/`: `design11.py` (the steps), `design13.py` (the driver
most boards run through), `design14.py` (a small board), `design16.py` (the large board with caves and rocks) and
`boulders.py` (the boulder brush's test field).

## What was achieved, in one paragraph

**Over 2 and 3 December a terrain method was built that copies how the author lofted Alpine Mining II by hand.**
It was built design by design, each one judged by the author in game or from renders. The method first lays a path
and the flat places, then the lofts beside the path. Mountains come as crest lines, and a mesh of points fills the
rest.

**The author judges the result good to look at, walkable and fit for combat.** Rivers, pits and varied hilltops are
the parts still missing.

## The method as it stands (design 16)

| step | what it does | where |
|---|---|---|
| 1 | the main path, one continuous line through the centre point, joined with its own turned copy | `design11.build`, `lay_road_turned` |
| 2 | flat areas (spawn, monument, village) as lofted fabrics at the path's height; the middle section, symmetric under the 180-degree turn; cave mouth faces | `lay_flat`, `design13.middle_plan`, `design16.wall_frames` |
| 3-4 | the first pass: small two-click lofts from the road's edge, bays given right of way, no crossings or crowding, far clicks moving on along the road, seated against flat areas | `design11.first_pass`, `design13.seat` |
| 5 | mountains as crest lines | `design11.peaks`, `CRESTS` |
| 6-7 | the mesh: points on every laid edge, on the crests, on the board's edges at trough heights, on basins, knolls and cave cover, turned copies across the seam; Delaunay, light easing | `mesh_points`, `mesh_fill`, `design12.basin_points` |
| 7a-7d | single blocks evened; caves carved with air boulders along winding courses of varying size; rocks with the plugin's boulder brush | `design16.tidy`, `carve`, `place_rocks` |
| 8 | water in closed basins; secondary paths painted onto the surface, never laid | `design12.water`, `design13.paint` |

**Every stage has its own wool colour in the world and in the renders**, so a fault can be traced to the stage that
made it. The colours are listed in `design11.STAGES`.

## What the author's feedback settled

**Each rule below cost at least one rejected design; keep them all.** They are the author's words reduced to rules.

- **One continuous main path, laid with the path tool.** Every other path is painted on at the end, thinner, as a
  surface colour that changes no height.
- **Lofts never crowd or cross.** Far clicks keep at least 3 apart and road clicks 2.5. No frame is shorter than 3
  blocks, and every bay on the inside of a bend gets a frame.
- **A flat area is joined by a run of frames or by none.** A lone connecting frame constrains the land around it.
- **No noodles:** no strip of terrain 1-2 blocks wide.
- **Cliffs only stepped:** 4, then 3, then 2. A single 4-block cliff that just ends is wrong.
- **Mountains reach in from the board's edges as polygon shards**, with the edges high. Half-moon hills and a map
  that falls away to one side lost the character.
- **The spawn sits on the path; the monument floats**, 3 obsidian high with its bottom 4 above the ground.
- **The middle must survive the rotation.** The road passes through the centre point and the middle is a symmetric
  section. The seam's row must match its turned copy within 1 block.
- **Caves are planned into the layout, not found afterwards.** A finished board has almost no wall tall enough for
  3 blocks of rock over a passage.
- **Caves are noodly, vary in size and may loop.** Headroom of at least 4 on the walking line keeps a jumping
  player's head clear. Walls must be smooth.
- **Rocks are places of their own.** Make them rounded, never pointy; tall thin stones only as a ring round a
  monument. Use at least one big flat rock, and rocks near cave mouths, one half hiding a mouth.
- **Flat rocks on slopes are laid with the boulder brush's `-a`**, pitch and yaw taken from the ground. The author
  tried draping (`-f`) and found one-block artifacts on corners.
- **Rocks in a group do not touch** and keep a small gap between them.
- **Varied shapes:** the author noticed that peaks, flat areas and lakes are all the same shape and size. Every
  peak is also a one-block ridge where some could be wide or a small plateau.
- **Rendering:** use the real in-game textured view with no grass layer and no marker blocks. Keep separate images
  of the clicks and lines.

**The record of how each rule arose is in this folder.** The round and design feedback files hold it
(`round1-feedback.md` to `round3-feedback.md`, `design7-feedback.md`, `design8-notes.md`, `night-feedback.md`), and
the commit messages of this branch from `09042680` on.

## Your tasks, in order

### 1. The write-up (the main deliverable)

**Write `REFLECTION.md` in this folder: what the method is, how it came about and where it stands.** Cover what
changed design by design from 10 to 16, and which piece of the author's feedback settled each change. Give numbers
where a script prints them: steps of 2 and 4 blocks, slim strips, seam mismatches, cave checks.

**Then compare the method with the three other ways terrain is made here, and say where each is better.**

- **The noise-map approach of the studio** (pgm-studio's grounds, themes and hills). It is simpler for a user in the
  browser, and the author finds it better at proper mountains standing on the terrain.
- **The most recent boards agents built with pgmvox.** Find them in `maps/` and `BOARDS-BUILT.md` at the repository's
  root.
- **The other session's rebuild of the author's Fire and Ice map**, which also used the loft. It is on branch
  `claude/compassionate-cerf-fg7m17` under `sketches/fire-and-ice/study/`; read its `LESSONS.md` and `README.md`.

**Answer the question the author is most curious about: can these ways be combined, or is this its own setting?**
An example of combining is noise mountains placed onto the mesh's unlaid ground, or on the crests. Try at least one
combination on design 16's board, render it and measure it.

**Say how close the method is to a bot playing it back in the game.** Every loft is a list of clicks, and the
boulder brush now follows the Arceon plugin's own code (`pgmvox.ground.arceon.rock`). Name what is not a click: the
mesh and the water, for instance.

### 2. pgmvox clean-up (hand this to a helper)

**Make the method a set of functions in pgmvox, with each design as data.** Every step gets a function, and nothing
is copied between scripts. Today each design is a script that rebinds the module attributes of the designs before
it, which is fragile.

**Describe a board as data, in one JSON or YAML file.** It holds the board's shape, the path knots, the places, the
flat areas, the band, crests, edges, basins, knolls, the middle, caves, rocks and painted paths. One builder then runs
the steps.

**Prove the refactor with the boards that exist:** design 14 and design 16 rebuilt from data must give the same
checks as now. Run the scripts on the branch first, record their printed checks, and compare after.

**Run `tools/prose-check.py` over every document you write or change.** This repository's `CLAUDE.md` has the
writing rules; keep to them.

### 3. Explorations (a helper may take one)

- **Boards that are not a rectangle:** an island of any polygon, rotated. What changes for the path and the first
  pass's aim at the board's edge?
- **Height planned into the layout:** one side a high cliff, one a low area.
- **A pit,** a deep closed basin with stepped sides.

### 4. Finishing design 16 (if time allows)

**Make design 16 a finished map:** some trees, one house, and the surface painted by angle, depth and material, so
grass, dirt and stone fall where they belong. The studio's slope band axis and this repository's
`WHAT-A-BOARD-IS-MADE-OF.md` are the guide. Report how the stage colours relate to this painting.

## What the cloud does not have

**The textured renderer and the local build server live on the author's machine only.** The renderer is `textured.py`
running the studio's EyeScene with the Minecraft client jar; the build server is where the worlds are written.

**Do not run `textured.py` or write worlds.** Use the height-line maps (`design11.top_map`) and pgmvox's own renders
instead. If you need the studio, set up your own as `pgm-studio/docs/cloud-setup.md` says. Pass the scripts no
world directory, so they write no world.

## What to hand back

**Finish with one commit per task, pushed, and a short report at the top of `REFLECTION.md`.** List what you did,
what you measured and what needs the author's eye, each with the file to open.
