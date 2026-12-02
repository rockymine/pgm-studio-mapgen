# Stepwise review — how the next sessions run

Agreed with the author on 2026-12-02, after landscape layout G failed (`round3-feedback.md`).

## The aim

**A tool set that shows in numbers what the author tells by eye.** It is built by going through the author's
judgements one step at a time, with the author watching, not by building a whole board and walking it after.

**The author judges by eye and in words; the numbers are mine.** Nothing in the world carries numbers or diffs.
I keep them, and use them to find the measurement that matches what the author says.

## The setup

- **Every edit is a step, and every step returns a diff** for me: heightfield steps through
  `pgmvox.ground.journal`, block steps the same on the world.
- **The steps stand side by side on the build server,** one copy of the board per step, in order, so the author
  can walk from one to the next and see what changed.
- **Placeholders only:** terrain one material, path one material, water, markers for trees and monuments.

## The order of steps

1. **The base: a rectangle,** as Alpine Mining. It removes one variable, the island's own shape, so the work is on
   making a bare block look like something.
2. **The spawn and the monument placed on it.** Their real heights do not matter yet.
3. **The heights of the places that matter:** spawn, monument, the middle, any others.
4. **The path network,** made the way the author made Alpine Mining II's, with Arceon's path command (`ARCEON-PATH.md`).
5. **The terrain, section by section round the path.** For each area beside the path, decide what it is first: a
   flat plateau, a steep cliff, a slope, and so on. Then try more than one way to make it:
   - Arceon's loft, as the author used it
   - my own system (pgmvox)
   - terrain first and the path painted on top: **a last resort only**
6. **Carving:** the cave, the river.

## The protocol

1. **One step at a time, in order.** The author looks at step n beside step n-1.
2. **When a step is wrong, the line stops there.** Nothing after it is looked at until it is right.
3. **Capture why it is wrong,** in the author's words, with where it stands.
4. **Find or make the number that shows it,** and check that it flags the bad step and passes a good one.
5. **Iterate the step** until the author accepts it; the number becomes a gate the generator must pass.
6. **Then the next step.**

## Already known before the session

- The path's turning against Alpine Mining II's (about 20° per 10 blocks, irregular), not a single curve.
- Steep ground made by a step whose intent is not steepness (`Journal.faults`): G's river, roads and levels.
- A recognisable stamp, such as a peak that is a perfect cone.
- The studio's destroyable rules (a default float, capped at 12) and its monument-seat checks.
