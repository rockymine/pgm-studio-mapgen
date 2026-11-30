# The author's ruling on build zones over joined land

rockymine judged the 39 flagged maps on 30 November 2026. His answers are in `verdicts-raw/` as he wrote them
and in `verdicts.csv` per zone, with coordinates.

**A build zone lying on land that is one landmass is a fault. A zone over a gap the land goes round is not.**
The two kinds the study separated are the two rulings.

| what the map has | fault | no fault | not judged |
|---|---|---|---|
| a zone on land only | 17 | 1 | 2 |
| a zone on land and a shortcut zone | 2 | 0 | 0 |
| shortcut zones only | 0 | 11 | 6 |

**Read as a rule, "a zone on land is a fault" agrees with him on 30 of 31 judged maps.** It says fault on 20
maps and he says so on 19; it says no fault on 11 and he says so on all 11.

## The map it gets wrong

- **`ctw/sootcombe` is no fault.** His note: the island is enclosed by void and the zone joins everything.
  Its zones #2 and #3 are 45–46 % void over a bay, the case `README.md` already lists as resting on the 50 %
  line.

`ctw/sable_marsh` was first marked a fault and then changed by him to no fault. The zone there only makes two
holes in one landmass buildable, which he says changes nothing on that layout.

## What he said about the kind

- **The zone is not needed, and it changes little in play.** A map that is one landmass throughout needs no
  build zone.
- **Where it comes from, in his account.** Build zones come from wool maps, where areas have to be bridged.
  The instructions described two islands forming a lane with a build zone between them. A model then built a
  map with no void in the middle and kept the zone. That account is his reading and was not traced here.
- **A bridge is not joined land.** On `dtcm/weirbank` the void at y 0 is continuous and only a bridge joins the
  sides, so the zone is right. `ctw/blastworks` is the same case. Both are shortcut zones and were ruled no
  fault.
- **A shortcut zone is an alternative route.** His notes on `ctw/emberhowe` and `ctw/orchard_holm` say so.

## Not judged

Six maps with shortcut zones were left open because the layout is too poor to reason about: `crystalline_quarry`,
`emberwood_vale`, `longstrand`, `medlock_drift`, `ashfall_scar`, `sonnet_holdfast`. `dtcm/sandscar_complex` is an
experiment and is not considered. `dtcm/elderwold` has no answer here; on the build-zone-gap page he wrote that
the map needs no such zone because it is one landmass.

## When the faults were built

Every map ruled a fault for a zone on land was built between 13 August and 14 September 2026: ten on
13 August and nine from 11 to 14 September. The one later map with such a zone, `sootcombe` of 28 September, is
the one he ruled no fault.

The phrase "build zone over void" enters this repository on 16 August, in the commit that records the author's
rulings. `WHAT-A-BOARD-IS-MADE-OF.md` now says the two teams' ground is joined by a build zone over void, never
by a land connection. Nine of the fault maps were built after 16 August.
