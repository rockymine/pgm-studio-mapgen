# Ground patterns, one at a time: a short labelling round on texture

**This folder holds two short rounds of pictures for rockymine to judge by voice: twelve single ground patterns, then ten pairs of patterns that meet on the same map.** The patterns are cut from the maps of the look-judge pilot (`../look-judge-pilot/`) and from three later boards whose nested patterns occur nowhere else. Each picture is a 24 × 24 block patch of real ground, drawn with the game's own block textures, under a neutral id.

**It is not the first word on texture.** The painting section of `WHAT-A-BOARD-IS-MADE-OF.md` (lines 171–345) was written from his answers to twelve texture sheets on 27 September 2026 (commit `1e22e609`, with two review commits the same day). The rounds were chosen to ask what those rulings do not already settle.

## 1. What is already ruled

**These rulings stand, and no item asks him to repeat one.** Each line names where it is written in `WHAT-A-BOARD-IS-MADE-OF.md`.

| Ruling | Lines |
|---|---|
| grass with podzol is a colour distance: harsh on a Plains tint, one floor on Mesa or Swampland | 191–194 |
| a ground is one tone carried by several textures; three or four blocks, not two; a path a third each, a floor a quarter each, dirt with coarse dirt half and half | 210–221 |
| half of 259 sampled patterns mix two blocks more than 60 RGB apart in one field, and that is the mottle | 222–226 |
| a noisy block is capped: cobblestone at or under 30% in stony ground | 228–230 |
| a ground of several tones is a main set with other sets inset; dirt at the centre, a hardened-clay ring, orange outside works, and clay at the centre of a dirt ring does not | 232–242 |
| a noise's stop list is how nesting is written; the main set goes in the middle, patches at the ends; even shares are a `cell` | 244–261 |
| random noise is small patches about five blocks across; scale 6–8 makes splotches of 17 blocks and more | 263–268 |
| a voronoi is never ground | 283–287 |
| a hue jump is a boundary, never a noise; named failing pairs (red sand in sand, gravel in sand, white clay in snow, light grey clay in red sand) | 299–304 |
| on the flat the edge between two grounds is ragged or blended, never banded; rock through grass belongs to the slope | 306–313 |
| the table of what each ground's set is made of, and what it is not | 324–345 |
| mossy cobblestone and cracked or mossy stone bricks are not ground | 425–427 |

**His remarks of 30 November add to these, and the rounds lean on them.** On Tallow Kilnrow he called the checkerboards of quartz, sandstone and contrasting clays painful and praised the ash-like part, where the colours harmonise and the nested blocks read as one, with a brown edge (`../look-judge-pilot/author-notes-by-map.md`, Tallow Kilnrow; `author-general-notes.md`). He named sandstone with quartz and grey with white clay as clashing on Quillon Saltworks, called Hollowcrown drab in its materials and Alderfen Holm colourful.

## 2. Which maps went in

**26 boards went in: 23 of the pilot's 25, and three later boards.** All are finished boards under `maps/` with a row in `maps/INDEX.md`.

**Two pilot boards were dropped.** `haiku_r2_canonical` and `haiku_r2_ctw_mid` are three untextured rectangles; he said twice in the pair test that neither is a map.

**Three boards outside the pilot were added for their nested patterns.** `redcut` (painted 27 September to the rulings, a dirt set ringed by hardened clay inside an orange set), `quarrymoot` (the same blocks in another order) and `sallowfen` (grass as the body, with podzol and an earth set inset) carry nested patterns that no pilot board has. The other nested patterns in the specs (Delverdale, Interchange, Karnbeck, Lymedown, Murkwick, Tanglecleft, Twingill, Whitstone Weald) were not scanned.

## 3. How the patterns were found

**The studio of this session did not answer, so it was started; no code was rebuilt and nothing in `pgm-studio` was changed.** MariaDB was started and the API was run from its existing build on `:7894`, with `Textures__AcceptMojangEula=true`, which fetched Mojang's 1.8.9 client jar.

**The studio's own reads do not answer for these maps, so its code was called from throwaway scripts.** All 26 are imported maps (a `map.xml` and a world, no sketch), and every read that would serve here — `themes/census`, `render/surface`, `incline`, `render/eye` — answers `SK6`, "the map has no stored sketch layout". `top-surface` answers, but with colours only.

**The scripts call the studio's own classes.** They read each world with `PgmStudio.Minecraft.Anvil.AnvilRegion`, classified blocks with `BlockRoles`, coloured them with `BlockPalette` and biome tints, took texture measures from `BlockLook`, and drew with `EyeScene`. They stay in the session scratchpad and are not committed.

**Each column's ground is the first block from the top that is not a tree, a plant, a placed object or a liquid.** A column whose first such block has air under it is a roof, a deck or an overhang and is left out. Stairs, slabs, glass, wool, fences and similar building pieces are left out of the mixtures.

**A pattern is a mixture that holds over many 8 × 8 tiles of one board.** Each tile is labelled by the blocks holding at least 10% of it; labels whose mixtures lie within 0.55 of each other (summed difference of block shares) are merged; a group covering at least 3% of the board's ground is a pattern. A tile on an edge between two grounds can land in either, so a pattern's mixture can carry a few percent of a neighbour or of a laid path.

**Where a board has a stored theme, world patterns are named after it.** The themes come from `specs/<slug>/*.refinement.json` or the older `*.layout.json`; for each theme the script takes the top course, band by band on the slope axis, and keeps the stop list in order. A world pattern takes the theme band whose blocks it shares best, weighted by how much of it lies within that band's slope range, and world patterns naming the same band are merged. The ten freeform boards and Cinderreach have no stored theme (the freeform ones are painted by Python in `freeform/lib/boards/`), so their patterns carry no theme name and no structure.

**129 ground patterns came out, 1 to 10 per board.** `patterns.csv` lists each with its mixture, where it lies and its measures.

**Two side faces of Mirkholt are catalogued beside them, `P1001` and `P1002`.** They are the front stack he praised and the rear face he criticised (section 6). A face is read off the exposed sides of the ground, not its top, so the two are left out of the counts in sections 4 and 5.

## 4. How often a pattern was copied

**Plain grass is the only pattern found on many maps: it is a pattern of its own on 14 of the 26 boards.** Measured as the same set of main blocks (each at 10% or more of the pattern), the next most shared are grass with stone (3 maps), grass with stone and andesite (3), grass with podzol (3) and grass with coarse dirt (3).

**Beyond those, mixtures are mostly one map's own.** 80 of 96 main-block sets occur on one map only. Gullhaven and Gullhaven DTM share five sets, being one island built twice. `maps_with_near_copy` in `patterns.csv` counts, for each pattern, the other maps holding a mixture within 0.35 of it, which repeats the same picture: grass is copied, little else is.

**The copying shows more in the specs than in the ground.** Gypsum Reach states one cliff stack of stone, sandstone and hardened clay strata under six of its themes, so one pattern stands behind six names. That is a reading of the spec files, not a count across boards.

## 5. Which rulings the patterns keep, by when they were built

**Most patterns break the one-tone ruling in every period, before and after 27 September alike.** Each cell is keeps / breaks; a pattern the ruling does not apply to is in neither. The periods follow the build dates in `../look-judge-pilot/author-notes-by-map.md`; the freeform boards carry only "September–October".

| Ruling (as read off a pattern) | August (34 patterns, 9 maps) | September before the 27th (11, 2) | after 27 September (36, 8) | freeform, Sep–Oct (48, 7) |
|---|---|---|---|---|
| three or four main blocks, not two | 20 / 7 | 4 / 6 | 18 / 13 | 18 / 19 |
| even shares among the main blocks | 7 / 20 | 2 / 8 | 11 / 20 | 14 / 23 |
| one tone: no two main blocks over 60 RGB apart | 4 / 23 | 2 / 8 | 9 / 22 | 9 / 28 |
| cobblestone at or under 30% | 3 / 1 | 2 / 1 | 6 / 1 | 23 / 0 |
| no mossy or cracked blocks as ground | 32 / 2 | 8 / 3 | 34 / 2 | 36 / 12 |
| no named failing pair | 32 / 2 | 11 / 0 | 36 / 0 | 46 / 2 |
| grass with podzol only under a tint that meets it | 1 / 2 | 0 / 0 | 2 / 0 | 0 / 1 |
| no voronoi as ground (spec) | 20 / 2 | 7 / 0 | 13 / 0 | — |
| noise grain at about five blocks (spec) | 0 / 6 | 0 / 0 | 6 / 1 | — |
| main set in the middle of the stop list (spec) | 1 / 1 | 0 / 0 | 3 / 2 | — |
| dirt centre, clay ring, orange outside (spec) | 0 / 1 | 0 / 0 | 1 / 0 | — |

**What reached the later maps is the spec-level rulings: no voronoi, finer grain, no named pairs.** The rulings read off the ground — one tone, even shares — are broken about as often after 27 September as before.

**The readings carry choices of this experiment, and they are stated here.** A main block is one at 10% or more of the pattern. "Even" is read as the largest main share at most twice the smallest; the rulings name a third, a quarter and a half but no tolerance. Tone is the largest RGB distance between two main blocks, with grass in its biome's tint.

**A mixture read in tiles includes what is laid in the ground.** A tile-based mixture counts a laid path or a deck inside the ground as part of it, which pushes some patterns over a count or a tone they would keep on their own. The spec-level rulings apply only to patterns matched to a stored theme.

## 6. Mirkholt, checked against its theme and its world

**Each of his four remarks on Mirkholt's texture is in the theme and shows in the world.** Mirkholt's spec paints by height (`themeByHeight` in `specs/opus5-mirkholt/opus5-mirkholt.refinement.json`): the low ground in the middle of the board, the front, takes theme `sike`; the ground at y 13–15 toward the spawns and wool rooms, the rear, takes `glade`. The world read below counts the exposed side blocks of the ground and the top block of every column standing at a drop, by the height of the column.

| His remark | In the theme | In the world |
|---|---|---|
| praised: the front's earth theme, stacked earth, a thin clay layer, then stone | `sike`'s wall: coarse dirt 1, dirt 2, clay 2, mossy cobblestone 2, andesite 3, then stone | faces of ground under y 13: dirt 35%, mossy cobblestone 15%, clay 13%, coarse dirt 13%, andesite 9%; a 2-block course of mossy cobblestone sits between the clay and the andesite |
| criticised: the rear face, a wall run mixing mossy cobblestone with other stone | `glade`'s wall is a `wallRun`: stripes of mossy cobblestone 3 wide, cobblestone 2, mossy stone bricks 3, gravel 2 | faces of ground at y 13–15: mossy cobblestone 28%, mossy stone bricks 25%, cobblestone 18%, gravel 18%, in vertical stripes |
| criticised: a rim of mossy cobblestone everywhere, hard generated edges | `glade`'s rim is mossy cobblestone with `rimEdges: drop`, so it follows every drop | at y 13–15, 52% of the columns at a drop are topped with mossy cobblestone; above y 15 23%; on the front ground 2% (its rim is coarse dirt) |
| criticised: too much podzol | `mirk`'s flat band is a `cell` of podzol, grass and coarse dirt, a third each | podzol tops 26% of the front ground, 12% of the y 13–15 band and 14% of the board |

**So the mossy rim is a rear and middle-band edge, not literally everywhere.** On the low front ground it is absent.

**The front stack and the rear face are in round 1, as R1-06 and R1-10.** A face is a side texture, so each is drawn from outside: picture 1 at 40° down, picture 2 at 15°. The front is the face at z −16 looking south, the rear the board's back edge at z −115 looking north; the boxes are in `key.csv`. They replace the forest-floor earth and the stone floor, which stay in the catalogue with their swatches; podzol on its own is already ruled ("Podzol sparsam", 30 November).

## 7. The swatches

**Every swatch is a 24 × 24 block patch drawn twice, at 480 × 480 pixels: from straight above and from the south at 40°.** From above the patch fills the frame at ground level, 20 pixels a block, so single blocks can be told apart. The 40° view looks at the same patch and shows what lies behind it. Both are drawn with `EyeScene` in Mojang's 1.8.9 sprites, flat light, no time of day.

**Tree trunks and leaves are left out of every swatch, so ground under a canopy shows.** Where a patch had more than 5% of its columns under trees, `key.csv` says so. Plants, boulders and laid paths stay.

**The patch is the place on that map where the pattern covers the most ground with nothing over it.** It is chosen by the share of its columns in the pattern's blocks, with a penalty for missing ground, roofs, water and relief; `key.csv` gives the x/z box, the ground height and that share for every swatch.

**112 of the 129 patterns have a swatch.** Two found no patch at all; fifteen were looked at and dropped because a roof, a house, a spawn pad, a cloud or a monument filled the patch instead of ground. Every round item was looked at. The Redcut swatch (R1-05) has a laid path across it and void in one corner, because no larger clean patch exists on that board.

## 8. The two rounds

**Round 1 asks one question of twelve single patterns: is this a good ground texture, acceptable, or bad — and why?** Four are nested and differ in which set is the body and which sits inside: a dirt set ringed by hardened clay inside orange, the same blocks with dirt straight in the orange, an ash noise of grey and black stained clay with earth and hardened clay inset, and grass with podzol and earth at its two ends.

**The other eight cover the ground kinds and his named contrasts.** Two come from Tallow Kilnrow, the praised ash and the criticised checkerboard. The rest cover plain grass, sand, rock through grass on a slope, Mirkholt's praised front stack and criticised rear face, a clay-and-rock ash from Cinderfall, and the two boards he set against each other for colour, Hollowcrown and Alderfen Holm.

**Round 2 asks one question of ten pairs that meet on the same map: do these two belong in the same world — yes, no or barely — and why?** Each pair is shown side by side (the two swatches) and as one patch cut across the seam where they meet, from above and at 40°. The pairs include the combinations he named as clashing (Quillon Saltworks, the Tallow checkerboard against its ash, Sunspit's grass-to-sand edge, Mirkholt's green edge on stone) and ordinary neighbours from boards he liked and from Hollowcrown and Alderfen Holm.

**The items were chosen to learn something new.** They are patterns that keep every readable ruling and may still look wrong, patterns that break one and may still look fine, nested orders the rulings do not mention, and seams, which the rulings say least about. Which ruling each item tests is in `key.csv` only.

**Run it one item at a time, in the order of the file.** Show the pictures of one row, ask its question, write his words down, and go on. The interviewer opens only `round1.csv`, `round2.csv` and the pictures they name; `patterns.csv` and `key.csv` name the maps and the rulings and are for reading the answers afterwards. After about ten items of round 1, ask whether anything is already plainly bad, and stop there if he wants to.

## 9. The measures

**`patterns.csv` describes each pattern with numbers that can later be set against his verdicts; none is a threshold.** `block_kinds` counts blocks at 2% or more; `main_blocks` those at 10% or more; `largest_share` and `evenness_max_over_min` describe the shares. 

**Colour and texture are measured separately, because mean colour alone did not tell blocks apart for him.** `mean_colour` is the share-weighted mean of the blocks' colours (grass tinted by its biome); `colour_spread_rgb` is the mean distance of the blocks from it; `max_main_pair_rgb` the largest distance between two main blocks.

**The texture measures are the studio's own.** `texture_contrast` is the share-weighted luma spread of the blocks' top sprites (`BlockLook`, the measure served by `GET /api/terrain/blocks`); `texture_contrast_range` the spread between the main blocks; `texture_construction` the construction words of the main blocks (the closed set of `GET /api/terrain/looks`). For each round-2 pair, `key.csv` gives the RGB distance between the two mean colours and the difference in texture contrast.

**Tallow Kilnrow's ash and Cinderfall's ground share six blocks, not all of them.** He says the same blocks are used one for one on a second map, which by the file order is Cinderfall. Over blocks at 3% or more of each, both carry black, grey and red stained clay, hardened clay, gravel and coarse dirt; Cinderfall adds andesite (16% of its ground), brown stained clay (15%), granite and cobblestone, and Tallow's ash adds orange stained clay. The overlap is 6 of 11 blocks. Cinderfall has no stored theme, so this is read off the ground.

## 10. Limits

- **The pattern finder is a tile clustering, not the painter's own map.** Boards painted by stored themes are named after them; the freeform boards are not, and their nesting is unknown.
- **The slope is the height step to the four neighbours, not the studio's `incline`.** Bands in `patterns.csv` (flat under 15°, slope to 40°, steep above) are this reading's.
- **The 40° view sees past the patch.** Neighbouring houses, water and void can appear in it.
- **Trees are left out of the swatches.** In the game the same ground sits under a canopy.
- **The build periods rest on recorded dates.** The freeform boards are only known as September–October, and Riftwater, Sandreach and Abbeymoor (October) count as after 27 September.

## Files

| File | Is |
|---|---|
| `round1.csv` | twelve items in the order to show them: item, the two pictures (from above and at 40°; for the two faces at 40° and at 15°), the question |
| `round2.csv` | ten items in order: item, the side-by-side picture, the seam from above and at 40°, the question |
| `swatches/` | `s????_top.jpg` and `s????_side.jpg` per pattern under a neutral id (`_side` and `_level` for the two faces); `r2-??_side_by_side.jpg`, `r2-??_seam_top.jpg`, `r2-??_seam_side.jpg` per round-2 item |
| `patterns.csv` | the 129 ground patterns and the two Mirkholt faces: map, build period, mixture, theme, structure and layer order, where it lies, families and copies, the measures and which readable rulings it keeps or breaks |
| `key.csv` | neutral id to map, pattern, x/z box and ground height for every swatch and item; for each round item the ruling it tests and why it was chosen; for round 2 the colour and contrast difference. The interviewer does not open it |
| `author-round1.csv` · `author-round2.csv` · `author-general-notes.md` | his verdicts, reasons and own words per item, and the general remarks he made between items (German) |
| `author-verdicts.md` | what his verdicts say: his statement on viewing distance, what predicts gut against schlecht and ja against nein, where he goes beyond the September rulings, the texture catalogue's construction words against his block families, and whether `minecraft-textures`' scorer agrees with him |
| `author-items.csv` | one row per judged item: map, pattern, verdict, his reason in English, pattern kind, September rulings kept and broken, main blocks with contrast and construction, tone and texture spread, the two scorers' findings, his whole-map remark and whether far and near differ |
