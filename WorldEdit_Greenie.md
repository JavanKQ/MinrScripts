# Greenie WorldEdit (GWE): what the user's rank can do

Source: the Minr forum thread https://forums.minr.org/threads/greenie-worldedit.8301/ (it blocks automated fetches; the user pasted the rules on 2026-12-15). Permission meanings: https://worldedit.enginehub.org/en/latest/permissions/

Applies to every map in this repo. Use it when planning anything to be built with WorldEdit.

## Requirements
- Creative mode.
- Only in the worlds **theta** or **epsilon**.
- The whole edit has to be inside regions where the user is a **member or owner** and that have the **worldedit flag**. Admins set these regions up.

## Always on / always off
- All side effects are off, **including block updates**.
- Throttled mode is always on.
- No editing entities.
- **Gravity blocks are disabled in WorldEdit regions** (sand, gravel and so on don't fall there).

## Size limits
| What | Limit |
|---|---|
| Volume of one edit or selection | **64,000 blocks** |
| Longest side of one edit | ~~100 blocks~~ **Wrong in practice:** on 2026-12-17 the user ran a selection 147 blocks long (56 x 1 x 147) without trouble. Real limit unknown; don't split edits just for length. |
| Regions one edit may touch | 40 |
| Generation commands (sphere, cylinder, ...) radius | 20 |
| Brush radius / brush range | 5 / 100 blocks |
| Nav wand and navigation commands | 100 blocks, and every block in between has to be in your regions |
| Expression commands (`//generate`, `//deform`) | 3 ms per block, 20 ms per edit |

**Suspected hidden cooldown (2026-12-18, user):** after several edits in a row, commands stopped working properly: a lantern `//replace` changed only 5 and then 0 blocks, and a plain `//replace water air` did nothing. Likely a cooldown or throttle on the rank ("Throttled mode is always on"). If results look wrong after a run of edits, wait and test with a trivial command before suspecting the command itself.

Known quirks (from the thread): polygonal selections may not fit region borders exactly, and biome or tree commands check a bigger area than the selection. Both are avoided by asking admins for a slightly bigger region than needed.

## Allowed (summary of the permission list)
- **Selection:** `//pos1` `//pos2` `//hpos1` `//hpos2` `//chunk` `//expand` `//contract` `//shift` `//outset` `//inset` `//trim` `//size`, wand and far wand.
- **Region edits:** `//set` `//replace` `//walls` `//faces` `//hollow` `//overlay` `//center` `//naturalize` `//smooth` `//line` `//curve` `//move` `//stack` `//deform` `//forest` `//flora` `//snowsmooth`, `//replacenear`, `/removeabove` `/removebelow` `/removenear`, `//fill` (incl. recursive), `//drain` `/fixwater` `/fixlava` `/snow` `/thaw` `/ex`.
- **Clipboard:** `//copy` `//cut` `//paste` `//rotate` `//flip` `/clearclipboard`. **Not** `//schem` (no schematic load or save).
- **Generation:** `//sphere` `//cyl` `//cone` `//pyramid` `//generate` (and biome shapes), `/forestgen` `/pumpkins`, revolve.
- **Brushes:** sphere, cylinder, splatter, clipboard, smooth, snowsmooth, ex, gravity, morph, deform, raise, lower, set, biome, forest, snow, paint, apply, with mask, material, range and size options.
- **Tools:** tree, stack, replacer, data cycler, flood fill, deltree, long-range build, info.
- **Other:** `//undo` `//redo` (own), `//clearhistory`, `/gmask` (global mask), biome list/info/set, `//count` `//distr`, `//calc`, `/searchitem`, `/chunkinfo` `/listchunks`, navigation (`/unstuck` `/ascend` `/descend` `/ceil` `/thru` `/jumpto` `/up`).

## Blocks that can't be set or copied with GWE
Place these by hand:
- **All pressure plates** (wood, stone, polished blackstone, both weighted plates). Script triggers on plates go in by hand.
- **Redstone parts:** redstone wire, repeater, comparator, all rails, moving piston.
- Command, chain and repeating command blocks, structure, jigsaw and test blocks, end and nether portals.
- Suspicious sand and gravel.
- **Plants:** all saplings, (short) grass, dead bush, flowers (dandelion, poppy, tulips, azure bluet, allium, lily of the valley, torchflower, sunflower, lilac, rose bush, peony, pitcher plant, open eyeblossom, cactus flower, pink petals, leaf litter, azalea), mushrooms, fungi and roots (crimson, warped), crops and stems (wheat, potatoes, carrots, beetroots, melon and pumpkin stems), cactus, sugar cane, lily pad, big dripleaf, sea pickle.
