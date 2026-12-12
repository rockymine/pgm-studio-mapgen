# Goal walks

A goal walk is a short film of the way a team walks to a goal, cut so the goal checks can be watched.
`goalwalk.py` makes one from a video file under `videos/`, and every number and picture in it comes from a studio.

## What a film shows

**Each goal is a title card, a walk from above, the same walk by eye, and a card of what the checks measured.** The
walk is one the goal checks take, as `GET /map/{slug}/goals?stations=1` lists it: a team's way from its spawn to the
location beside the goal, or the way from that location out to the nearest open sky, which OB40 measures.

**Two kinds of walk can be filmed side by side.** The goal checks judge the way placing the fewest blocks, which the
read answers for `aim=reach` and a film follows by default; `aim=travel` is the shortest way, building up a pillar or
dropping off a wall wherever that is shorter. From above both trails are drawn, edged blue and white, and by eye the
picture splits in two where the walks part. A pillar or a drop is named on the picture as it happens, in the word
and rise `GET /map/{slug}/walk` gives that step.

**The grade of the way runs under the timeline.** Each location's `grade` is the studio's, the degrees from level of
the way ahead over the stretch the studio grades by. The strip under the sight bar is grey where the way is level, yellow to red up to 45
degrees and blue where it falls, and the picture names the grade where the player stands. From above the way's
steepest climb is ringed with its degrees once the player reaches it, and the last card names where it lies.

**A climb of 30 degrees or more is also shown from the side.** The stretch is the one the goals read names as the
way's steepest climb, its `climb` from `from` to `to`, seen once from each side with the player climbing it and its grade
beside it, because a stair cut into the far face is hidden from the near one.

**The walk is coloured by what a player standing on it sees of the goal.** Green is seen ahead, an eye facing the way
it walks sees the goal. Amber is seen turning round, only an eye looking in any direction does. Red is hidden, and a
dashed stretch is under a roof.

**The colours are the studio's own, location by location.** Nothing in this script works sight out again.

**From above, the board is the studio's eye looking straight down.** The trail grows as the player walks, a line
joins player and goal wherever nothing stands between them, and the goal is ringed.

**By eye, the pictures are `render/eye` at the player's eye along the walk.** The goal's box is framed in the picture,
solid where it is in sight and dashed where blocks stand in front of it, with an arrow at the edge when it is out of
the picture. The status, open sky or roof, a minimap and a bar of the whole walk sit over it. At the end the eye
turns to face the goal.

**The bar is laid out by each location's `along`, the share of the way the goals read states.** OB42's mark on it is
the range an OB42 finding on the board is held to, so it stands where the check reads. A board raising no OB42 shows
no mark, since the studio states a rule's range on its findings alone.

**The last card lists each check for the goal's kind with its number, what raises it and whether it raised.** A
monument or core is judged by OB40 to OB42, and by OB43 where the studio still serves it, a wool room by WL23 and
WL24. What raised is read from `GET /map/{slug}/preflight`, a finding being the goal's where its `subjects` name the
goal and its `measured` value is the goal's own. What raises each rule is its sentence from `GET /rules`.

## Making one

```
film/goal-walk/goalwalk.py film/goal-walk/videos/<name>.json --out <dir>
```

**The studio is the one `tools/drive.py` drives.** `PGM_STUDIO_API` names it, or the candidates are asked
`GET /api/health` in turn; `PGM_STUDIO_TOKEN` signs it in as `tools/studio_token.py` allows, and a 429 is asked
again after its `Retry-After`.

**The boards have to be built on the studio first.** `tools/drive.py specs/<slug> "<Name>"` stores and exports them
(`notes/goal-check-boards.md`, *Rebuilding them*). The studio needs block textures for `render/eye`, so it runs with
`Textures__AcceptMojangEula=true` and a network that reaches `launcher.mojang.com`.

**A film takes about a second a picture.** The eye is drawn 15 times a second of film and each picture shown twice, so
a 250 block walk at 8 blocks a second is about 470 pictures. `--keep` keeps the drawn pictures under
`<dir>/<name>.work/`, and a second run reuses them; delete that folder once a board or a walk changes.

## A video file

**A video file names the goals to film, in order, and the words to put over them.** Nothing else is stated in it.

| key | what it is |
|---|---|
| `title`, `intro` | the opening card: a title and its lines |
| `speed` | blocks of walk a second of film; 5.6 is a sprinting player |
| `aim`, `segments[].aim` | the walk filmed, `reach` (the default) or `travel` or `comfort` |
| `segments[].slug`, `goal` | the board and the goal's name as the goals read names it |
| `segments[].walk` | `attack` (the default), `defend`, or `sky`, the walk out to open sky |
| `segments[].team` | the team whose walk is filmed; absent takes the first team of the kind `walk` names |
| `compare`, `segments[].compare` | a second aim to film beside the first |
| `segments[].label`, `board`, `intro` | how the goal and its board are named on screen, and the title card's lines |
| `segments[].verdict` | the author's ruling, `fine` or `fault`; the last card says whether the checks agree |
| `segments[].notes` | captions, each shown from `from` to `to`, as shares of the walk |

**A caption states a number only where the read states it.** The walk's numbers move when a board is rebuilt, so a
note is checked against `GET /map/{slug}/goals?format=text` before a film is cut.
