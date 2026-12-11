# The author's reading of the scan's offenders, 11 December 2026

The scan (`scan.py`, `report.md`) counts the faces of each wool room that meet the void. The author walked its
offenders and named what each one gets wrong. The rulings behind them are S292 (a wool room is defended from its
corner, with two faces on void; three open is fine) and S293 (ground on every side is the failure).

**A face is against the void when the void starts at the room.** Marlstone Steps and Mootgate have void 6 to 7
blocks out past a strip of land, and the author reads both as fully on land.

**A corner room can be defended.** Two faces on void make the room a corner, and a defence holds the rest.

**Open ground is one fault with two cases.** A room that can be reached from several sides is impossible to defend.
A room reached through one thin land connection is the same fault in a milder form, because players can hold the
connection.

**A room sits at the end of a lane.** A room placed on land with no lane leading to it is a fault of its own, even
when it has void faces. No Blocks Placed (CommunityMaps, designed in the studio by people) is the example of lanes
leading to the wool.

**A room is seen.** Attackers find a wool by sight, not only by the goal marker in the sky. Defenders see their own
wool from their spawn. A room hidden behind walls or a village is a sightline fault, apart from its void faces.

**The room region fits the building.** A region much larger than the building's footprint makes the room harder to
wall in; it changes the cost of the defence, not whether the room is defensible.

| world | room (x, z) | the author's reading | case |
|---|---|---|---|
| ctw/coldstore | 84..86, 27..32 and copies | buried | buried |
| ctw/frostvault | -106..-104, -56..-51 and copies | buried | buried |
| ctw/thornfell | -85..-66, 110..124 and copies | a house on open ground, four sides exposed, one way in through the land connection at 55, 97 | open, one connection |
| ctw/haiku_ctw_rush | -10..9, 20..29 and copy | open land, the room reachable from several sides; impossible to defend | open, many sides |
| mixed/overwall | -52..-37, 24..39 and copy | as haiku_ctw_rush, and large walls block the room's sight: from spawn a left, right, left and right turn before a defender sees the wool | open, many sides; sightline |
| ctw/marlstone_steps | all rooms | fully on land; no lane anywhere | on land; no lane |
| ctw/medlock_drift | red 35..44, 70..79 | one face to the void, otherwise open and not defendable; aims at the middle of a clamp (two void faces) and misses | open, many sides |
| ctw/mootgate | all rooms | land all round, hidden in a random village; defenders see the wool from spawn, attackers only the goal marker | on land; sightline |
| ctw/slatefold_studio | all rooms | one face on the void, three on terrain; not defendable. The region is much larger than the building. A void gap along the whole north face of blue and light blue would make it a corner room with two void faces; it would still lack a lane | one void face; region; no lane |
