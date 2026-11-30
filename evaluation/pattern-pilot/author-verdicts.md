# What rockymine's verdicts on single patterns and seams say

**Read from close up, his verdict follows how far apart the textures of a pattern's main blocks are, and how far apart their colours are. How many September rulings a pattern keeps does not predict it.** He judged twelve single patterns and ten seams by voice, blind, on 30 November 2026 (`author-round1.csv`, `author-round2.csv`, `author-general-notes.md`). This file sets those answers against his September rulings, the texture catalogue in `rockymine/minecraft-textures` and its scorer. Each item's row is in `author-items.csv`.

**Twelve and ten items are few.** Every count below names its items. Where a reading uses a cut-off, the cut-off is stated and is not offered as a threshold. Where a claim rests on my own coding of his German reasons, it is marked *(coded)*.

## 1. His statement after the interview

**Distance changes the verdict, and the close view is the one that counts.** He praised the ash pattern of Tallow Kilnrow when he saw the whole map from far away. Seen close in the swatch it falls apart, and the close view is what showed him the problems. So the close verdict replaces his earlier praise. It does not contradict his September rulings. *(Summary of spoken German, passed on by the interviewer; recorded as his ruling.)*

**Maps are played at close range.** Players walk straight across the ground. A mixture that does not harmonise within a small area is bad, however it looks from afar.

**The same probably holds for the other ash map.** He thought the floating island with the lava middle harmonised from a distance, and believes its close cut-outs were rather bad. He was unsure it was the same map, because he remembers coal blocks in a cut-out. **That cut-out was Cinderfall.** Of the 129 catalogued patterns, only Cinderfall's carry coal blocks (P525, P253, P307, P286). The judged items holding coal are R1-11 and the left side of R2-10, both P525 at 3% coal. Tallow Kilnrow's ash (R1-03) holds none.

**He names his own caveat.** He may be oversensitive here, and other people may not share his dislike of random noise. His verdict is still the measure for these maps.

**On `minecraft-textures`.** It came out of the September period and showed that real block textures were needed, for him and for an agent. Little was built on it towards rules afterwards. He suspects that is hard, because things he finds trivial are not seen as trivial by agents.

## 2. The verdicts

### Round 1: twelve single patterns

The September column counts the readable rulings kept and broken, as `patterns.csv` records them. "Tone" is the largest RGB distance between two main blocks (a main block holds 10% or more). "Texture range" is the spread of sprite contrast between the main blocks.

| item | map | verdict | his reason, in one line | kind | September kept / broken | tone | texture range |
|---|---|---|---|---|---|---|---|
| R1-01 | Riftwater | geht | plain grass: boring and empty, flowers would help | single block | 2 / 0 | 0 | 0.0 |
| R1-02 | Sunspit | schlecht | too much sandstone; sand and sandstone too close in texture, so nothing subtle happens | noise, ringed | 6 / 3 | 5.8 | 7.8 |
| R1-03 | Tallow Kilnrow | schlecht | from above alone acceptable; flat clays among very active earth and gravel, clay inside earth, grey against brown | noise, nested | 6 / 3 | 146.0 | 25.0 |
| R1-04 | Hollowcrown | gut | top view great; stone through grass on a hill tells a story | rock through grass on a slope | 4 / 2 | 76.2 | 11.7 |
| R1-05 | Redcut | geht | the ground is great; the brick and granite path ruins it | nested noise of cells | 10 / 0 | 41.5 | 6.6 |
| R1-06 | Mirkholt (front face) | schlecht | earth too thick, clay too hard a switch, mossy cobblestone underground, layers boring | layered stack | 4 / 3 | 151.3 | 29.1 |
| R1-07 | Alderfen Holm | gut | rather good; podzol wants a dirt ring in places; two grass tints a plus | noise, ringed | 6 / 3 | 62.3 | 7.1 |
| R1-08 | Tallow Kilnrow | schlecht | a checkerboard is not ground; only inside a built setting | checker | 5 / 2 | 187.8 | 4.2 |
| R1-09 | Quarrymoot | gut | the blocks fit, also as noise; dirt patches too small, should sit in hollows | nested noise of cells | 10 / 0 | 11.0 | 6.6 |
| R1-10 | Mirkholt (rear face) | schlecht | wallpaper of the noisiest blocks; mossy blocks "a crime" | wall run | 6 / 1 | 35.2 | 18.2 |
| R1-11 | Cinderfall | schlecht | far too much; right colours combined wrongly; netherrack too red; think in rings | unknown (freeform) | 4 / 1 | 197.6 | 22.6 |
| R1-12 | Sallowfen | gut | rather good; podzol against grass, more dirt would help | nested noise | 7 / 2 | 54.4 | 1.7 |

**Four of his twelve reasons are mostly about something other than the ground pattern.** R1-01 is about flowers, a path and a river edge. R1-05 is about a laid path. R1-03's verdict comes from quartz and sandstone that only the 40° view shows. R1-06 is about how thick the courses of a face are. *(coded)*

### Round 2: ten seams

| item | map | verdict | his reason, in one line | colour distance of the two means | contrast difference | shared main block | worse side's tone / texture range |
|---|---|---|---|---|---|---|---|
| R2-01 | Riftwater | knapp | judged the paths: too noisy; the blocks themselves fit | 42.4 | 1.2 | grass | 77.0 / 17.4 |
| R2-02 | Gypsum Reach | knapp | path fits in grass, not in sand; use depth and sandstone slabs | 56.0 | 2.7 | none | 4.6 / 7.8 |
| R2-03 | Sunspit | knapp | grass and sand cross at random at the edge; wants a clearer edge | 63.7 | 3.0 | grass | 104.9 / 4.0 |
| R2-04 | Tallow Kilnrow | nein | quartz against earth and clay too strong, and each side already conflicts | 211.3 | 6.7 | none | 146.0 / 25.0 |
| R2-05 | Quillon Saltworks | nein | quartz against the sand-gravel mix; neither side's mix works | 50.0 | 10.3 | smooth sandstone | 206.1 / 15.9 |
| R2-06 | Mirkholt | nein | dirt against mossy cobblestone; gravel against dirt and grass | 43.5 | 5.9 | grass, mossy cobblestone | 91.7 / 18.1 |
| R2-07 | Alderfen Holm | ja | the boulder fits; the dirt-podzol patch on grass is fine | 21.8 | 0.6 | grass | 62.3 / 7.1 |
| R2-08 | Quarrymoot | knapp | wants a transition layer of rock or earth between orange clay and grass | 52.8 | 11.5 | none | 11.0 / 6.6 |
| R2-09 | Hollowcrown | ja | stone and earth as base materials, on a slope | 41.1 | 0.4 | grass | 76.2 / 11.7 |
| R2-10 | Cinderfall | nein | far too much noise; the worst example | 9.1 | 2.8 | andesite, hardened and brown clay | 197.6 / 22.6 |

**He was unsure which edge to judge in two seams, R2-06 and R2-07, and judged paths rather than the seam in three, R2-01 to R2-03.** So only five round-2 answers are about the meeting of two grounds as such *(coded)*.

## 3. What predicts his verdict

### Round 1

**The rulings kept or broken do not predict gut against schlecht.** The four gut items break 2, 3, 0 and 2 readable rulings (R1-04, R1-07, R1-09, R1-12). The six schlecht items break 3, 3, 3, 2, 1 and 1 (R1-02, R1-03, R1-06, R1-08, R1-10, R1-11). R1-05 keeps all ten and is geht, for its path.

**No single ruling does better.** "One tone" is broken by 4 schlecht and 2 gut items. It is kept by 2 schlecht, 2 gut and 1 geht. It gets R1-04 and R1-07 (gut, broken) and R1-02 and R1-10 (schlecht, kept) wrong. "Even shares" is broken by 3 schlecht and 3 gut. "Three or four blocks" is broken only by R1-12, which he called gut.

**Read whole, the rulings do explain the two gut items that "one tone" gets wrong.** R1-04 is rock through grass on a slope, which the rulings allow (lines 310–313). R1-07 is podzol with grass under the Swampland tint, which they also allow (lines 191–194). The 60 RGB cut-off is a reading chosen for the pilot, not his. His own exceptions are where the pilot's "one tone" column goes wrong.

**Texture range sorts his verdicts best.** The four largest ranges, from 18.2 to 29.1, are all schlecht (R1-03, R1-06, R1-10, R1-11). No gut item goes above 11.7. Three of those four mix flat clays with noisy earth or gravel in one field, which is his own stated reason on R1-03. The fourth, R1-10, mixes noisy blocks with structured ones.

**The two schlecht items with small ranges fail for other reasons.** R1-08 is a checker of blocks 188 RGB apart. R1-02 has too *little* texture difference: on top, sandstone and smooth sandstone are one sprite, so the pattern is two textures, sand and a flat sandstone, close to half and half. The catalogue's `collapse` reading says the same.

**Tone spread sorts the rest.** The four largest tone spreads in round 1, from 146 to 198 RGB, all belong to schlecht items (R1-11, R1-08, R1-06, R1-03). Gut items reach at most 76. Put the two spreads together and every schlecht item except R1-02 lies above every gut item on at least one of them. Both geht items lie within the gut range. This sorts twelve items after the fact; it is not a threshold.

**Pattern kind: the three structured patterns were all schlecht.** They are the layered face R1-06, the checker R1-08 and the wall run R1-10. His reasons tie each failure to the kind together with the blocks. A checker belongs only in a built setting. A wall run needs smooth blocks of clear colour. A layered face should vary in thickness and be broken up by noise. Among noises, two gut (R1-07, R1-12) and two schlecht (R1-02, R1-03). The four nested patterns were two gut (R1-09, R1-12), one geht (R1-05) and one schlecht (R1-03), so nesting as such does not predict his verdict.

**Viewing distance changes five of the nine round-1 verdicts that have a whole-map remark beside them.** The whole-map remarks are in `../look-judge-pilot/author-notes-by-map.md`.

| pattern | far (whole map, 30 November) | near (round 1/2) |
|---|---|---|
| Tallow ash, R1-03 and the right side of R2-04 | noise part good: large areas, not aggressively mixed, brown edge | schlecht; nein |
| Mirkholt front face, R1-06 | stacked sensibly: earth, a thin clay layer, stone | schlecht |
| Sunspit sand, R1-02 | calm, harmonious block choice | schlecht |
| Cinderfall, R1-11 and R2-10 | exciting, consistent fiery palette, extremely noisy | schlecht; nein, the worst |
| Mirkholt ground, R2-06 | wins on landscape texturing (gravel, stone, biomes) | nein |
| Hollowcrown, R1-04 and R2-09 | drab in its choice of materials | gut; ja (upward) |
| Riftwater, R1-01 and R2-01 | holds up close | geht; knapp (slightly down) |
| Tallow checker R1-08; Mirkholt rear R1-10; Quillon R2-05; Alderfen R1-07 and R2-07 | bad; weak; clashing; good | unchanged |

**Every pattern that fell between far and near carries flat and noisy blocks together, or noisy blocks over a large face.** The one that rose, Hollowcrown, is grass, stone and andesite: all noisy, close in contrast, on a slope. *(coded)* This is consistent with his statement that close range is what play sees.

### Round 2

**Nothing measured across the seam itself separates ja from nein.** The distance between the two mean colours puts both the smallest (R2-10, 9.1) and the largest (R2-04, 211.3) among the nein items. The two ja items are the two smallest contrast differences (0.4, 0.6), but R2-08 has the largest difference (11.5) and is only knapp. A shared main block is present in both ja items, two of four knapp and three of four nein. The nein items share the most.

**Construction family across the seam does not separate them either.** Every pair shares at least one family. The two ja pairs are noise blocks on both sides (grass, podzol, dirt, stone, andesite), but so is R2-01, which is knapp for its paths.

**What separates nein is the sides, not the seam.** Every nein has a side that breaks a block-level ruling: mossy cobblestone as ground (R2-06), or the named failing pair gravel in sand (R2-05). Or it has a side with a tone spread of 146 RGB or more (R2-04, R2-05, R2-10). No ja or knapp item has either.

**The 146 is read off these ten items and is not a threshold.** Texture range agrees: four of the five largest worse-side ranges are nein. The exception is R2-01 at 17.4, where the range lies inside one noisy family (stone at 11.8, cobblestone at 29.2) and he judged the paths. His own reasons say the same for R2-04, R2-05 and R2-10: he names conflicts within each group before the seam.

**A transition band could not be measured from these files.** No seam was read for a third material along it. He asked for one in R2-08 and for a clearer edge in R2-03 (section 4).

## 4. Where he goes beyond or against September

These are candidate amendments in his words, not rules.

**Kept every ruling, and he still faulted it.**
- R1-10, rear face, schlecht. It keeps three-or-four, even shares, one tone and the cobblestone cap, and breaks only "mossy is not ground". *Candidate:* „Wenn man so ein Tapetenmuster verwendet, dann kann man dafür glatte Blöcke verwenden, die klare, einheitliche Farben haben.“ A stripe or wall-run pattern takes smooth blocks of clear colour, never noisy or structured ones.
- R1-05, Redcut, geht. It keeps all ten rulings, and he praised the ground. The loss comes from a laid path. *Candidate:* „Der Ziegelstein ist gefährlich, weil der sehr stark strukturiert ist und das Grid-Muster mit sich bringt“, among otherwise very smooth blocks. A strongly structured block beside smooth ones contrasts too hard, even when each is harmonious on its own.
- R1-02, Sunspit sand, schlecht. It keeps one tone at 5.8 RGB. *Candidate:* one tone needs real texture difference. Sand and sandstone lie „im Texturspektrum so nah beieinander, dass kaum subtile Unterschiede entstehen“, and he wants more of the sand family (end stone, mushroom block). The September table already names "more of the sand family", and this sharpens it.
- R1-09, Quarrymoot, gut, but he faulted the dirt patches. *Candidate:* „Flecken … könnten auch Mulden sein in dem Terrain, damit das Ganze nicht nur vom Finish her unterschieden ist.“ A patch of another set is large and bound to a landform. This extends the rulings' "a large patch is a feature, and a feature is a shape" to the inset sets themselves.

**Broke rulings, and he called it good.** R1-04 (breaks even shares and one tone), R1-07 (even shares, one tone, grain) and R1-12 (three-or-four, even shares). For R1-04 and R1-07 the rulings' own slope and tint exceptions cover the break, so these do not go against September. For R1-12 he faults the podzol share and asks for „mehr Erde dazumischen“, which is the even-shares direction. R1-07's grain is scale 12 against the rulings' "about five blocks", and he did not mention grain. *Open:* the grain ruling may matter less for grass-podzol noise than for others.

**Against a ruling in substance.**
- **Seams.** The rulings say that on the flat the edge between two grounds is ragged or blended, never a laid strip (lines 306–308). He now says, for grass and sand (R2-03): „eher eine klarere Kante zwischen dem Sandabschnitt und dem Grasabschnitt“. Random mixing at the edge „wirkt unlogisch“, and birch planks could be the edge. For orange clay and grass (R2-08): „eine Transitionsschicht aus Gestein oder Erde“. *Candidate:* between grounds of very different colour, a clear edge or a transition course of rock or earth, not a random blend. Whether this covers sand-grass or only clay-grass is his call.
- **Faces.** The rulings speak of courses under a meadow (turf, two courses of dirt, then stone) and not of how a visible face is drawn. *Candidates from R1-04 and R1-06:* earth at most four blocks thick including the top block. Grass on stone is fine; stone on earth is not. Courses vary in thickness and are wavy. Clay goes in blobs rather than a run-through course. Rock courses carry noise rather than flat bands. A single straight course of another rock reads as an artefact.
- **Paths.** A path is either earthy (dirt, coarse dirt, spruce planks) or stony (gravel, andesite, cobblestone), never gravel among earth. Path material matches the step material (R1-01, R1-11, R2-01). A path in sand is solved with depth: a block lower, with sandstone slabs at the edge (R2-02).
- **Colour over realism.** „am Ende geht es viel um die Farbgestaltung … und nicht unbedingt, dass die Blöcke auch Sinn ergeben“ (R1-06). He also suggests ordering a multi-colour ground in rings: yellow, orange and red clay, then hardened clay and granite, then brown and black (R1-11).

**The Tallow ash pattern and its nesting order.** Its stop list ends with coarse dirt then hardened clay. That puts clay patches inside earth rings, the order the rulings call wrong (lines 239–242). His praise came from the far view (section 1). Close up, he names exactly that flaw: „brauner Ton liegt ohne klare Trennung innerhalb der Erde“. He also faults gravel among the clays, and grey against brown and red. So the close verdict agrees with the nesting ruling and is not an exception to it. *(Inferred: his „brauner Ton“ is the hardened clay, which is brown on screen; the pattern holds no brown stained clay.)*

**His claim that Cinderfall uses Tallow's blocks one for one.** Measured, the two share 6 of 11 blocks (README §9). Today he judged both close up, and both fall apart for the same stated reason: flat clays among noisy blocks, too much at once. Cinderfall adds andesite, granite and cobblestone, three of the noisiest sprites in the set (23.5, 35.4, 29.2), and has 11 block kinds at 2% or more against Tallow's 5.

**He named netherrack, which the measured cut-out barely holds.** He named netherrack in both Cinderfall items. Netherrack is not in P525 at 2% or more, but it is in two other Cinderfall patterns (P667 4%, P286 7%). *(Inferred: he saw it at under 2% in the cut-out, or read red stained clay as it.)*

## 5. The block families he named, and the catalogue's words

**The catalogue can express four of his five groupings, but only by combining words, and it misfiles the blocks he complained of most.** His groupings: bricks and stone bricks; planks, which all have lines; blocks with a drawn edge, such as polished andesite; noisy blocks; smooth blocks. The catalogue's closed set is `flat`, `noise`, `ramped`, `dithered`, `tiled`, `panelled`, `bevelled`, `masonry`, `inlaid`, `grained-x` and `grained-y`, as flags rather than one word each. The families below are my grouping of the flags *(coded)*: masonry with grain, then masonry, then flat, then inlaid, then bevelled, then the rest. The paintable blocks are on their top face, wool excluded.

| family (flag rule) | paintable blocks, top face, contrast | his word |
|---|---|---|
| lined: `masonry` + `grained` | all six planks (8.7–26.2); mushroom stem; nether bricks | planks with lines; nether bricks misfiled |
| coursed: `masonry`, no grain | bricks 29.7, stone bricks 18.0, cracked stone bricks 19.7; dark prismarine; obsidian. On the side face, sandstone, smooth and red sandstone, hay bale join | bricks and stone bricks; obsidian misfiled |
| flat: contrast under 8 | every stained clay, hardened clay, clay, sandstone and red sandstone tops, quartz (also `bevelled`), snow, packed ice, coal block | smooth |
| bevelled: drawn edge | polished andesite, granite and diorite; chiseled stone bricks; prismarine bricks; **mossy cobblestone 35.8**; soul sand; emerald; lapis | drawn edge, but mossy cobblestone, which he calls very noisy, sits here |
| inlaid | **coarse dirt 26.0**; **mossy stone bricks 17.6**; iron and coal ore | no word of his; coarse dirt is "active" to him, mossy stone brick a brick |
| noise: none of the structure words | grass, podzol, dirt, gravel, cobblestone, stone, andesite, granite 35.4, diorite, sand, red sand 8.7, end stone and others | noisy, but the family runs from 8.7 to 35.7 |

**Where the words do not match his groupings:**
- **Mossy cobblestone is `bevelled`, not noisy.** It is the block he condemned in four items (R1-06, R1-10, R2-06, Mirkholt far).
- **Mossy stone bricks and coarse dirt are `inlaid`.** The inlay test switches off `masonry` for a sprite painted onto a host, so mossy stone bricks lose their brick word.
- **"Noisy" has no word in the studio's served set.** `emit_look.py` drops `noise` as "the absence of the others", so `GET /terrain/looks` can say a block is noisy only through its contrast number. He separates calm noise (stone 11.8, red sand 8.7) from very active noise (dirt, coarse dirt, gravel, cobblestone, granite). Only `contrast` carries that line.
- **Granite.** He says granite, plain and polished, brings an edge texture. The catalogue gives `bevelled` only to the polished one.
- **Netherrack** is not in the studio's paintable palette.

**How he judged the families he saw combined** *(coded from his reasons)*:
- flat with flat, close in colour (R1-05 ground, R1-09): good.
- flat with flat, far apart (R1-08 checker, R2-04 and R2-05 quartz with clays): bad.
- noisy with noisy, close in contrast and colour (R1-04, R1-07, R1-12, R2-07, R2-09): good, and every ja.
- flat with very active noise in one field (R1-03, R1-11, R2-05 gravel with sandstone, R2-10): bad, and the core of his "too much noise".
- noisy or bevelled with structured in a structured pattern (R1-10): bad.
- coursed or edged among flat blocks (R1-05's path): too strong.
- lined with earth (spruce planks in dirt, R1-12): recommended. Lined among grass or sand (birch, R2-03): too contrasting.

## 6. Does the existing scorer agree with him?

**No. On the nine round-1 items that have a stored theme, neither scorer separates his good from his bad.** The scorers were run from a scratch import of the read-only repository. Each read the theme pattern behind the item (`scorer.score_theme` with `distinct=True`, and `boardscore.pair_readings` over the same pattern). R1-01, R1-04 and R1-11 come from freeform boards with no stored theme, so neither scorer can read them.

| scorer | flags schlecht items | flags gut items | the one it leaves clean |
|---|---|---|---|
| `scorer.py`: repeat, collapse, mush, clash | 3 of 5 (R1-02, R1-03, R1-10) | 2 of 3 (R1-09, R1-12) | R1-06, R1-08 (schlecht) and R1-07 (gut) |
| `boardscore.py`, every reading | 4 of 5 | 3 of 3 | only R1-08, the checker he called „in die Tonne treten“ |
| `boardscore.py`, only readings `RULES.md` has not retired (`mottle`, `course`, `collapse`) | 3 of 5 (R1-02, R1-03, R1-06) | 2 of 3 (R1-07, R1-12) | R1-08, R1-10 (schlecht) and R1-09 (gut) |

**Where it does agree, it agrees for his reason.**
- `collapse` on R1-02 is his "sand and sandstone too close".
- `mottle` ×8 on R1-03 is his "flat clays among active earth and gravel".
- `course` on R1-06 flags mossy cobblestone laid as a course. It also flags dirt, coarse dirt and andesite courses, which he did not fault as blocks.
- The retired `soup` reading fires three times on R1-10 (mossy cobblestone with cobblestone, cobblestone with gravel, mossy stone bricks with gravel), which is his complaint. `soup` was retired because it also condemns coarse dirt with dirt, a pair he endorses.

**Where it disagrees, it is blind to what he looks at.**
- **A checker is never a fault.** `mottle` fires only inside noise, turbulence or cell, so R1-08 (188 RGB apart) and Tallow's quartz checker come back clean. To him those are the clearest failures.
- **Grass is read at a fixed temperate tint** (`#79c05a`), not the biome's. So `mottle` fires on both swamp grass-podzol-dirt noises he called gut (R1-07, R1-12). The September ruling says the Swampland tint is exactly what reconciles the pair.
- **`clash` condemns red sand with red sandstone and with orange clay**, three findings on each badlands pattern (R1-05, R1-09). He called that combination „ganz toll“ and good. `RULES.md` already names `clash` as retired.
- **It reads a theme, not a world**, so it cannot see laid paths: the cause of R1-05's geht and R2-01 to R2-03's knapp.
- **It has no reading for share, patch size, layer thickness or what sits next to what across a seam.** It reads pairs inside one pattern, so no round-2 verdict can be compared with it. Per side, its findings repeat round 1's: the clean sides include R2-04's quartz checker and R2-02's grass.

**Summed over the nine, the counts run the wrong way.** R1-09, which he called gut, carries four distinct findings. R1-08, which he called worst-but-one, carries none.

## 7. What `minecraft-textures` holds that the mapgen instructions do not use

- **Construction flags and contrast per block and face.** `WHAT-A-BOARD-IS-MADE-OF.md` speaks of noisy blocks and caps cobblestone, but names no contrast number and no construction word. `GET /terrain/blocks` serves them, and the instructions never say to read them.
- **`collapse`**: sandstone, smooth sandstone and the double slab are one sprite on top. It explains R1-02 and appears nowhere in the instructions.
- **The texture-arm probe result** (`RESULT.md`): agents read `contrast` and never compared `texture`. This is his point that what is trivial to him is not to an agent.
- **What the catalogue cannot say yet**, from section 5: "noisy" as a word, mossy cobblestone as noisy, and the brick-ness of mossy stone bricks.

## 8. What stays his call, and the next small step

1. Does a clear edge or a transition course replace "ragged or blended" between grounds of very different colour, for sand and grass too, or only for clay and grass (R2-03, R2-08)?
2. Is texture range (flat beside very active noise in one field) a ruling he would state, and is mossy cobblestone noisy or structured to him?
3. Do the face rules (earth at most 4, wavy courses, no stone over earth) join the painting section?
4. Next small step: write sections 4 and 5 into the painting section as his candidate lines, for him to strike or keep. Nothing new is built.
