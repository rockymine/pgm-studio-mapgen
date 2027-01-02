# What a block holds

## Definition

A part states what its blocks hold in `contents`, a list of entries with `at` as the block's `[x, y, z]`.

## Fields

| block | fields of the entry |
|---|---|
| a sign | `lines`, up to four of `text`, `color`, `bold`, `italic`; a line is at most 90 pixels wide |
| a head | `head`, a picture's hash; on the floor `turn`, 0 facing north |
| a banner | `color` and `patterns`, each a `pattern` code and a `color` |
| a chest | `items`; a leather item takes `color`, a `skull` takes `head` |

`color: "team"` takes the colour of the team whose land the block stands on. A block that a later piece takes loses what it held. A turned or mirrored copy turns its heads and swaps a banner's left and right.

## Usage

**Look a head up.** `https://headdb.net/api/v1/heads?q=<word>` answers heads, and the field `texture` is the hash. Use only a hash that a search or the author gave, never a guessed one. Upload no head picture: a person does that. Two are uploaded: `925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec` shows Claude, and `d41c94cedeef76416e2067537b46192ec252b8024dea9ced6b88ce51fc3f7371` shows PGM Studio.

**Choose a head for something about half a block large**, such as a fruit, a fish or a screen, or for the end of a larger object.

**Hang a banner on a block.** A banner needs a full block behind it or below it, and a free block in front of it. It works as cloth: a flag, or a mark over a door.

Example: a sign on a post that names a direction.

```json recipe
{"kind": "blocks", "parts": [{"name": "post", "blocks": [[0, 0, 0, 85, 0]]},
  {"name": "sign", "blocks": [[0, 1, 0, 63, 8]],
   "contents": [{"at": [0, 1, 0], "lines": [{"text": "Harbour"}]}]}]}
```

## Check and adjust

`POST /preview?format=text` lists what every block holds, so read it before placing. Check the direction a sign or a head faces with a picture from the front.
