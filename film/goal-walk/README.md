# Goal walks

A goal walk is a short film of the way a team walks to a goal, cut so the goal checks can be watched.
`goalwalk.py` makes one from a video file under `videos/`, and every number and picture in it comes from a studio.

## What a film shows

**Each goal is a title card, a walk from above, the same walk by eye, and a card of what the checks measured.** The
walk is one the goal checks take, as `GET /map/{slug}/goals?steps=1` lists it: a team's way from its spawn to the
location beside the goal, or the way from that location out to the nearest open sky, which OB40 measures.

**Two kinds of walk can be filmed side by side.** The goal checks judge the way placing the fewest blocks, which the
read answers for `aim=reach` and a film follows by default; `aim=travel` is the shortest way, building up a pillar or
dropping off a wall wherever that is shorter. From above both trails are drawn, edged blue and white, and by eye the
picture splits in two where the walks part. A pillar or a drop is named on the picture as it happens.

**The grade of the way runs under the timeline.** Each location's `grade` is the studio's, the degrees from level of
the 8 blocks of way ahead. The strip under the sight bar is grey where the way is level, yellow to red up to 45
degrees and blue where it falls, and the picture names the grade where the player stands. From above the way's
steepest climb is ringed with its degrees once the player reaches it, and the last card names where it lies.

**The walk is coloured by what a player standing on it sees of the goal.** Green is seen ahead, an eye facing the way
it walks sees the goal. Amber is seen turning round, only an eye looking in any direction does. Red is hidden, and a
dashed stretch is under a roof.

**The colours are the studio's own, location by location.** Nothing in this script works sight out again.

**From above, the board is the studio's eye looking straight down.** The trail grows as the player walks, a line
joins player and goal wherever nothing stands between them, and the goal is ringed.

**By eye, the pictures are `render/eye` at the player's eye along the walk.** The goal's box is framed in the picture,
solid where it is in sight and dashed where blocks stand in front of it, with an arrow at the edge when it is out of
the picture. The status, open sky or roof, a minimap and a bar of the whole walk with OB42's 60 percent mark sit
over it. At the end the eye turns to face the goal.

**The last card lists each check for the goal's kind with its number, its limit and whether it raised.** A monument
or core is judged by OB40 to OB42, and by OB43 where the studio still serves it, a wool room by WL23 and WL24. What raised is read from
`GET /map/{slug}/preflight`, and what each rule means from `GET /rules`.

## Making one

```
PGM_STUDIO_API=http://localhost:<port>/api film/goal-walk/goalwalk.py film/goal-walk/videos/<name>.json --out <dir>
```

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
