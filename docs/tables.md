# Tables in articles

`{{Game table|Weather}}` shows a table that a script in `tables/` builds from the game files, and
`{{Game table|Weather|pictures=Arctic}}` one group of its pictures. After a game update they change by themselves.

`lua/GameTable.lua` displays them. It reads `generated/tables/<Name>.lua`, which holds the table's `columns`, `rows` and `pictures`.

## Adding a table

1. Write `tables/<name>.py` with `build(game)`. It returns `columns` (each with `label` and `type`), `rows`, and optionally `pictures`.
   `game.rows("Weather/D_WeatherEvents.json")` reads a game table; `scripts/game_data.py` has the other helpers.
   Raise a `ValueError` that says what is wrong if the game data isn't as expected.
2. Add it to `tables/tables.json` with its script, generated file and wiki page.
3. Add tests, run the generator, and commit the generated file with the rest.

```bash
python scripts/generate_tables.py --in-dir ../Data/InGameFiles --out-dir . [--only Weather]
```

## Column types

| Column type | Shows |
|-------------|-------|
| `text` | The text as it is |
| `number` | A number, sorted as a number |
| `list` | Several texts, separated by commas |
| `lines` | Several texts, one per line |
| `item` | An item with its icon, through `Template:Item icon` |
| `creature` | A creature with its icon, through `Template:Creature icon` |
| `file` | A picture, 50 pixels wide |

A column can have `sort` (`number` sorts "+125" or "600s" by their numbers). A table can have `class` (CSS classes, such as `sticky-col-table`
for a first column that stays visible) and `align` (such as `center`).

## Tables with their own layout

A table that needs a layout of its own can have `lua(game)` instead, which returns the whole Lua file, and its own display module.
The ore tables (`tables/ores.py`, `Module:OreDistribution`, shown with `{{Ore Distribution}}`) do that, and so do the [Bio-Lab](bio-lab.md) and the [creature sounds](creature-sounds.md).
`tables/ores.py` takes the ore lists from `World/D_VoxelDistributionRegion.json`, but only those of maps that the wiki has (`LIST_PREFIXES`), and stops if an ore has no item name.
`generated/OreDistributionData.lua` holds these `lists` with the weight of each ore, and `lua/OreDistribution.lua` displays them.

## When a table fails

If a table fails, its last file stays, the others are still updated, and the workflow run ends as failed with the reason. A table that shrinks to less
than half its rows (or its size, with its own layout) also fails, as that usually means broken input. If a game update really removed that much, run "Update Generated Data" by hand
with the table's name in `accept_smaller`.
