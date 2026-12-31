# Wool rooms

## Definition

**A wool room sits in a corner, two faces on void.** A room with ground all round is nothing to hold.

## Usage

**Give it ordinary ground either side and behind**, since its foundation is bedrock down to y 0. A face counts as on void when the void is within 3 blocks of the **wall**, and `wool room in corner` wants two.

**A roof with `overhang: 1` and one free block between wall and void meets both `house floor hidden` and `wool room not walked round`.** Flush walls show the floor. Two free blocks are a strip to walk along, and so is one under no overhang.

**A door stands 2 blocks or more inside the edge of the protection**, one free and then the redstone line. A default house can fail this: state the house, its doored wall 2 blocks inside.

**It needs a way in**: an edge with ground or a build area.

**Two wools are equally far from the attacking spawn.** A deep wool and a walk-in beside it is a fault.

**A room's building defaults to its region inset one block**, and `house` separates building and protection area. `roomStyles` in the refinement binds `wool` and `spawn`. An absent key is a bedrock box and `null` is open ground, so bind both. Each is `{"style": ..., "paint": [...]}`, where `style` holds `foundation`, `storeys`, `roof`, `porch`, `front`, `beams` and `doorway`, without `kind` or `shell`.

**An iron cube stands outside the shell, in the ring.** On a spawn it is 3 cubed and regrows; alone it is 4 cubed and mined once. A cube beside a spawn takes space from the hall.

## Check and adjust

`room unreachable`, `wool door meets ground` and `wool zone has room for its line` judge the doors.
