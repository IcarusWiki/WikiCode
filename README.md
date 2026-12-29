# Icarus Wiki Code

The Lua modules, styles, scripts and generated data behind the interactive parts of [icarus.wiki.gg](https://icarus.wiki.gg), the wiki of the game *Icarus*.
Data that comes from the game updates by itself after a game update.

This repository was called TreeUI until December 2026.

## What it makes

| Part | On the wiki | Guide |
|------|-------------|-------|
| Trees | Viewers for talents, creature talents, blueprints, the workshop and missions | [docs/trees.md](docs/trees.md) |
| Tables | Tables of game data in articles: weather, food, phenotypes, ores | [docs/tables.md](docs/tables.md) |
| Bio-Lab | The Bio-Lab's store and a build planner for its legendary weapons | [docs/bio-lab.md](docs/bio-lab.md) |
| Creature sounds | The button in creature infoboxes that plays the bestiary sound | [docs/creature-sounds.md](docs/creature-sounds.md) |

## How changes reach the wiki

```text
IcarusWiki/Data             game files, updated after each game update
        |                   starts "Update Generated Data"
generated/                  Lua data made by scripts/ and tables/
        |                   "Publish Lua Data" runs by itself on main
icarus.wiki.gg

lua/ css/ gadgets/          code written by hand
        |                   someone runs "Publish Lua JS CSS"
icarus.wiki.gg
```

**This repository holds the true version of every page it publishes.** Edits made on the wiki to those pages are overwritten.
Which file goes to which page, and how to add one: [docs/publishing.md](docs/publishing.md).

## Folders

| Folder | Contents |
|--------|----------|
| `lua/` | Lua modules that build the HTML |
| `css/` | Styles, most of them loaded with TemplateStyles |
| `gadgets/` | JavaScript that runs in readers' browsers as MediaWiki gadgets. Rules for them: [docs/gadgets.md](docs/gadgets.md) |
| `tables/` | One script per table, and their list `tables.json` |
| `scripts/` | The generators and the publisher |
| `generated/` | Lua data made by the scripts. Don't edit it by hand; run the scripts again |
| `tests/` | Tests in Python and, for the JavaScript, Node |

`Sandbox.wiki` is an example page with all trees.

## Working locally

Clone [IcarusWiki/Data](https://github.com/IcarusWiki/Data) next to this repository. Python 3.12 is what the workflows use.

```bash
python scripts/generate_tree_data.py --in-dir ../Data/InGameFiles --out-dir ./generated
python scripts/generate_tables.py --in-dir ../Data/InGameFiles --out-dir .
python -m pytest tests
```

The tests need `pytest` and the Data repository. Without Node, the JavaScript tests are skipped.
To use the files of an installed game instead of the Data repository, see [docs/trees.md](docs/trees.md#using-an-installed-game).
