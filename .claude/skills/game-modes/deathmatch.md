# Team deathmatch, score boxes and rage

## Definition

**A fighting mode without building is a shooter match**: kills, score boxes or rage decide it. In rage the sword and the bow kill at once.

## Fields

State `rage: true` in the intent. A player starts each life with one arrow and earns one for each kill.

State free for all, everybody against everybody, with `starts` in the intent in place of `teams` and `spawns`. Each start is `x`, `z` and a `turn` with 0 south, and the symmetry copies it. State `maxPlayers` and how the match is scored, such as `killPoints` and `timeLimit`. A goal that belongs to a team is refused; control points stay.

## Usage

**Keep the map close and contained**, not a field.

**Put spawners in the middle** that give golden apples, and arrows where the kit's bow is not infinite. Each gives some cover and may be sunk into the ground.

**Make a score box easy to know and to reach**: near or beside a spawn, at the end of a corridor or of a cave tunnel, with a way from the spawn. Put much cover round it.

**Give high ground to shoot from**, which lets a player farm kills. A shop turns kills into an edge (`shops`).

**Choose rage for a natural setting.** Natural ground is slow to move over and trees give the cover. A house is locked, so nobody hides inside.

## Surroundings

**Spread the starts over the whole map, at least 12 blocks apart in a straight line.** Nothing is built at a start. Paint a mark where one should be seen, and state a place for a shop's keeper.

## Check and adjust

The studio complains of a start with no ground under it, or from which a player walks to fewer than half of the others without placing a block.
