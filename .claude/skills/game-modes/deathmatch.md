# Team deathmatch, score boxes and rage

## Decide

- **Keep the board close and contained**, not a field.
- **Spawners in the middle** give golden apples, and arrows where the kit's bow is not infinite. Each gives some cover
  and may be sunk into the ground.
- **A score box is easy to know and to reach**: near or beside a spawn, at the end of a corridor or of a cave tunnel,
  with a way from the spawn. Put much cover round it.
- **High ground to shoot from** lets a player farm kills.
- **A shop turns kills into an edge**: see `shops`.

## Rage

**The sword and the bow kill at once, and a natural setting wants this mode.** Natural ground is slow to move over and trees give the
cover. A house is locked: nobody hides inside.

State it with `rage: true` in the intent. A player starts each life with one arrow and earns one for each kill.

## Free for all

**Everybody against everybody is stated with `starts` in the intent, in place of `teams` and `spawns`.** Each is
`x`, `z` and a `turn` with 0 south, and the symmetry copies it. State `maxPlayers` and how the match is scored, such as
`killPoints` and `timeLimit`. A goal that belongs to a team is refused; control points stay.

**Spread the starts over the whole map, at least 12 blocks apart in a straight line.** The studio also complains of
a start with no ground under it, or from which a player walks to fewer than half of the others without placing a
block.

**Nothing is built at a start.** Paint a mark where one should be seen, and state a place for a shop's keeper.
