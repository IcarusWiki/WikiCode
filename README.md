# Icarus Wiki Tree UI

Interactive tree viewers for [icarus.wiki.gg](https://icarus.wiki.gg) showing the game's Talent Trees, Animal Talent Trees, Workshop Trees, Mission Trees, and Blueprint (Tech) Trees, and tables of game data in articles. The repo is built around MediaWiki Lua modules, TemplateStyles CSS, and a shared JavaScript gadget.

## Wiki Page Mapping

| Local file | Wiki page |
|-----------|-----------|
| `lua/TreeCore.lua` | [Module:TreeCore](https://icarus.wiki.gg/wiki/Module:TreeCore) |
| `css/shared.css` | [MediaWiki:Gadgets/treeCore/main.css](https://icarus.wiki.gg/wiki/MediaWiki:Gadgets/treeCore/main.css) |
| `common.js` | [MediaWiki:Gadgets/treeCore/main.js](https://icarus.wiki.gg/wiki/MediaWiki:Gadgets/treeCore/main.js) |
| `lua/TalentTree.lua` | [Module:TalentTree](https://icarus.wiki.gg/wiki/Module:TalentTree) |
| `generated/TalentData.lua` | [Module:TalentTree/TalentData](https://icarus.wiki.gg/wiki/Module:TalentTree/TalentData) |
| `css/talent.css` | [Module:TalentTree/styles.css](https://icarus.wiki.gg/wiki/Module:TalentTree/styles.css) |
| `lua/AnimalTalentTree.lua` | [Module:AnimalTalentTree](https://icarus.wiki.gg/wiki/Module:AnimalTalentTree) |
| `generated/AnimalTalentData.lua` | [Module:AnimalTalentTree/AnimalTalentData](https://icarus.wiki.gg/wiki/Module:AnimalTalentTree/AnimalTalentData) |
| `lua/WorkshopTree.lua` | [Module:WorkshopTree](https://icarus.wiki.gg/wiki/Module:WorkshopTree) |
| `generated/WorkshopData.lua` | [Module:WorkshopTree/WorkshopData](https://icarus.wiki.gg/wiki/Module:WorkshopTree/WorkshopData) |
| `css/workshop.css` | [Module:WorkshopTree/styles.css](https://icarus.wiki.gg/wiki/Module:WorkshopTree/styles.css) |
| `lua/MissionTree.lua` | [Module:MissionTree](https://icarus.wiki.gg/wiki/Module:MissionTree) |
| `generated/MissionData.lua` | [Module:MissionTree/MissionData](https://icarus.wiki.gg/wiki/Module:MissionTree/MissionData) |
| `css/mission.css` | [Module:MissionTree/styles.css](https://icarus.wiki.gg/wiki/Module:MissionTree/styles.css) |
| `lua/TechTree.lua` | [Module:TechTree](https://icarus.wiki.gg/wiki/Module:TechTree) |
| `generated/TechData.lua` | [Module:TechTree/TechData](https://icarus.wiki.gg/wiki/Module:TechTree/TechData) |
| `css/tech.css` | [Module:TechTree/styles.css](https://icarus.wiki.gg/wiki/Module:TechTree/styles.css) |
| `lua/OreDistribution.lua` | [Module:OreDistribution](https://icarus.wiki.gg/wiki/Module:OreDistribution) |
| `generated/OreDistributionData.lua` | [Module:OreDistribution/Data](https://icarus.wiki.gg/wiki/Module:OreDistribution/Data) |
| `lua/GameTable.lua` | [Module:GameTable](https://icarus.wiki.gg/wiki/Module:GameTable) |
| `generated/tables/<Name>.lua` | `Module:GameTable/<Name>`, as listed in `tables/tables.json` |
| `lua/BioLab.lua`, `css/biolab.css` | `Module:BioLab`, `Module:BioLab/styles.css` |
| `generated/BioLabData.lua` | `Module:BioLab/Data`, as listed in `tables/tables.json` |
| `biolab.js`, `gadgets/bioLab.json` | `MediaWiki:Gadgets/bioLab/main.js`, `MediaWiki:Gadgets/bioLab` |
| `gadgets/druidTabberSync.js` | `MediaWiki:Gadgets/druidTabberSync/druidTabberSync.js` |
| `gadgets/uploadMultipleFiles.js` | `MediaWiki:Gadgets/uploadMultipleFiles/main.js` |
| `site/Common.js` | `MediaWiki:Common.js` |

The shared CSS and JS are loaded as a MediaWiki gadget (`treeCore`) on all pages. Tree-specific CSS is loaded with TemplateStyles only when the corresponding Lua module is invoked.

The publisher stops at a page that doesn't exist, so that a typo doesn't create one. To publish a new page, add `--allow-create` with its title to the workflow.
Pages of tables don't need that: every page in `tables/tables.json` is created if it's missing.

## Bio-Lab

`{{#invoke:BioLab|render}}` shows the Bio-Lab's store and a build planner for its legendary weapons, `{{#invoke:BioLab|render|weapon=Biotech Maul}}` one weapon.
`tables/biolab.py` reads the weapons from the game files. `tables/biolab_pictures.json` moves connector points that don't fit the wiki's flat pictures;
a new weapon works without an entry.

The planner is a gadget of its own, loaded on pages in `Category:Pages using Bio-Lab`, which the module adds. It shares no code with `common.js`.
Editors can write the HTML it reads, so it treats page data as untrusted. Keep the rules at the top of `biolab.js`.
Its tests need Node: `node --test tests/biolab.test.js` (`pytest` runs them too).

## Other Wiki Scripts

Three scripts that have nothing to do with the trees are kept here too, so that changes are tested and tracked:

- `gadgets/druidTabberSync.js` keeps the tabs of an article in step with those of its infobox. It clicks tabs by itself, so it must ignore tabs inside links to
  other addresses: an editor could otherwise send every reader to another site. Its tests need Node: `node --test tests/tabber_sync.test.js` (`pytest` runs them too).
- `gadgets/uploadMultipleFiles.js` adds the upload of several files to `Special:Upload`. File names are untrusted and must never be inserted as HTML.
- `site/Common.js` runs on every page for everyone. Put new code in a gadget that loads only where it's needed instead.

Their gadget definitions and styles are still edited on the wiki.

## Tables in Articles

`{{Game table|Weather}}` shows a table that a script in `tables/` builds from the game files, and
`{{Game table|Weather|pictures=Arctic}}` one group of its pictures. After a game update they change by themselves.

To add a table:

1. Write `tables/<name>.py` with `build(game)`. It returns `columns` (each with `label` and `type`), `rows`, and optionally `pictures`.
   `game.rows("Weather/D_WeatherEvents.json")` reads a game table; `scripts/game_data.py` has the other helpers.
   Raise a `ValueError` that says what is wrong if the game data isn't as expected.
2. Add it to `tables/tables.json` with its script, generated file and wiki page.
3. Add tests, run the generator, and commit the generated file with the rest.

```bash
python scripts/generate_tables.py --in-dir ../Data/InGameFiles --out-dir . [--only Weather]
```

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

A table that needs a layout of its own can have `lua(game)` instead, which returns the whole Lua file, and its own display module.
The ore tables (`tables/ores.py`, `Module:OreDistribution`) do that.

If a table fails, its last file stays, the others are still updated, and the workflow run ends as failed with the reason. A table that shrinks to less
than half its rows (or its size, with its own layout) also fails, as that usually means broken input. If a game update really removed that much, run "Update Generated Tree Data" by hand
with the table's name in `accept_smaller`.

## Architecture

```text
data.pak                    Installed Icarus data archive
        |
scripts/rebuild_ingamefiles.py  Python script: clears InGameFiles/ and extracts pak paths as-is
        |
InGameFiles/*               Game data exports (source of truth)
        |
scripts/generate_tree_data.py   Python script: parses, resolves, normalizes
        |
generated/*.lua             Lua data modules (positions, metadata, connections)
        |
lua/*.lua                   MediaWiki Lua: builds HTML from data
        |
css/*.css                   TemplateStyles: layout, theming, responsiveness
        |
common.js                   MediaWiki gadget: tabs, tooltips, SVG lines, pan
```

## Files

### Lua Modules

| File | Purpose |
|------|---------|
| `lua/TreeCore.lua` | Shared utilities: canvas creation, node positioning, SVG connection fallback, wiki page lookup, search box, hover box data, string helpers |
| `lua/TalentTree.lua` | Talent tree renderer with top-bar tabs, talents/solo mode toggle, rank badges, level counters, and rich JSON tooltips |
| `lua/AnimalTalentTree.lua` | Animal talent renderer using the same talent presentation patterns |
| `lua/WorkshopTree.lua` | Workshop tree renderer with sidebar navigation and wiki page links |
| `lua/MissionTree.lua` | Mission tree renderer that follows the in-game mission menu: map selection, mission cards, zoom and search |
| `lua/TechTree.lua` | Blueprint tree renderer with tier tab bar (Tier 1-5) |
| `lua/OreDistribution.lua` | Tables of how often each ore occurs, used through `Template:Ore Distribution` |
| `lua/GameTable.lua` | Shows any table of `tables/`, used through `Template:Game table` |

### Generated Data

All files in `generated/` are auto-generated. Do not edit them manually; re-run the script instead.

| File | Contents |
|------|----------|
| `TalentData.lua` | `tab_order`, `views`, `nodes`, `connections` |
| `AnimalTalentData.lua` | `animal_order`, `animals`, `lookup`, `nodes`, `connections` |
| `WorkshopData.lua` | `category_order`, `categories`, `nodes`, `connections` |
| `MissionData.lua` | `region_order`, `regions`, `nodes` (including card sizes and prospect metadata), `connections` |
| `TechData.lua` | `tier_order`, `tiers`, `nodes`, `connections` |
| `OreDistributionData.lua` | `lists`: the ores of each of the game's ore lists with their weights |
| `tables/<Name>.lua` | `columns`, `rows` and `pictures` of a table in `tables/tables.json` |

### Stylesheets

| File | Scope |
|------|-------|
| `css/shared.css` | All trees: theme colors, layout, nodes, hover boxes, search, shared mobile behavior. Also every rule that TemplateStyles rejects (`color-mix`, masks, `zoom`, `:focus-visible`, `:has()`) |
| `css/talent.css` | Talent tree tabs, mode toggle, column artwork, rank badges, sub-sections |
| `css/workshop.css` | Workshop sidebar and category buttons |
| `css/mission.css` | Map selection, mission cards, toolbar |
| `css/tech.css` | Blueprint tier bar, name plates, set badges, symbols |

The trees have no theme colors of their own. `css/shared.css` derives them from the wiki theme's variables, so lines, plates,
tabs and hover boxes follow the theme a reader picks. Parts on top of game artwork use the `--iww-tree-art-*` variables, which
stay dark in light themes. Game pictures, skulls, tier badges, currencies and rewards keep the game's colors.

### JavaScript

`common.js` is loaded as a MediaWiki gadget and provides:

- Tab/sidebar switching for workshop, mission, and blueprint trees, plus talent tabs and modes
- Hover boxes: blueprints show what they unlock and where they're crafted, workshop items show their costs, talents show their levels
- Search in the blueprint, workshop, talent and mission trees, by name and by what a blueprint set unlocks
- SVG connection drawing from `data-iww-tree-connections`
- Drag-to-pan on `.iww-tree-content-area`
- Mission tree zoom (two levels)
- Mobile behavior: workshop nodes are scaled to 50 percent, blueprint nodes to 70 percent and mission cards to 65 percent on small viewports; talent trees keep their native sizing; JS panning is disabled so native scrolling takes over

### Scripts

`scripts/rebuild_ingamefiles.py` clears `InGameFiles/` and re-extracts the installed
`data.pak` into it, preserving the archive's directory structure exactly as stored.

`scripts/generate_tree_data.py` reads `InGameFiles/` JSON and writes the Lua data modules in `generated/`.
Use `--in-dir` and `--out-dir` to point it at a sibling checkout during automation.

`scripts/generate_tables.py` writes the data of all tables (see [Tables in Articles](#tables-in-articles)). `tables/ores.py` takes the ore lists from
`World/D_VoxelDistributionRegion.json`, but only those of maps that the wiki has (`LIST_PREFIXES`), and stops if an ore has no item name.

Usage:

```bash
python -m pip install -r requirements.txt
python scripts/rebuild_ingamefiles.py
python scripts/generate_tree_data.py
```

By default the extractor reads:

```text
D:\Games\Steam\steamapps\common\Icarus\Icarus\Content\Data\data.pak
```

If needed, override the source or destination with `--pak` and `--out`.
If `pyuepak` cannot download `oo2core_9_win64.dll` automatically on first run,
provide a local copy with `--oodle-dll`.
On Windows, `scripts/rebuild_ingamefiles.py` will prefer
`%USERPROFILE%\anaconda3\python.exe` when it exists so it uses the same Anaconda
3.11 environment that the repo's dependency install typically targets. Override
that choice with the `ICARUS_WIKI_PREFERRED_PYTHON` environment variable if needed.

### Wiki Templates

| File | Purpose |
|------|---------|
| `Sandbox.wiki` | Example wiki page invoking workshop, mission, talent, tech, and animal talent trees via `{{#invoke:}}` |
| `TalentsSolo.wiki` | Legacy static reference for solo talents |

## Game Data Files

All files live under `InGameFiles/` in subdirectories matching the pak's directory structure.

### Talents/

| File | Key fields | Used for |
|------|-----------|----------|
| `D_TalentArchetypes.json` | `Model`, `DisplayName`, `Icon` | Top-level ordering and labels. Models group archetypes like `Player`, `Workshop`, `Blueprint`, `Prospect`, `Creature`, and `Solo`. Row order is display order. |
| `D_TalentTrees.json` | `Archetype`, `DisplayName`, `Icon` | Sub-tree definitions. Each tree belongs to one archetype. |
| `D_TalentViews.json` | `LineMethod` | Default routing hint per view type (`YThenX`, `XThenY`, `ShortestDistance`) |
| `D_Talents.json` | `Position`, `Size`, `DisplayName`, `Description`, `Icon`, `ExtraData`, `RequiredTalents`, `RequiredRank`, `Rewards`, `DrawMethodOverride`, `TalentType` | Main node table for talents, workshop items, blueprints, animal talents, and mission graph nodes. `TalentType: "Reroute"` marks invisible routing waypoints. |

### Prospects/

| File | Key fields | Used for |
|------|-----------|----------|
| `D_ProspectList.json` | `DropName`, `Description`, `FlavourText`, `ProspectImage`, `Difficulty`, `RequiredTech`, `TimeDuration`, `OnProspectAvailability`, `Metadata.RequiredFeatureLevel` | Mission card content: player-facing titles, descriptions, preview art, difficulty, timers, feature gates, and structured flavor text such as operator, biome, mission, and terms |

### DLC/

| File | Key fields | Used for |
|------|-----------|----------|
| `D_DLCPackageData.json` | `DLCName`, `Icon` | Badge on missions whose `RequiredFlags` name a DLC package |

### Items/

| File | Key fields | Used for |
|------|-----------|----------|
| `D_ItemsStatic.json` | `Itemable.RowName` | Bridge table from item names to `D_Itemable` entries |

### MetaWorkshop/

| File | Key fields | Used for |
|------|-----------|----------|
| `D_WorkshopItems.json` | `Item.RowName` | Bridge table from workshop item names to `D_ItemsStatic` entries |

### Traits/

| File | Key fields | Used for |
|------|-----------|----------|
| `D_Itemable.json` | `DisplayName`, `Description`, `Icon` | Terminal table providing display names, descriptions, and icon paths for items |

### Item Resolution Chain

Workshop and blueprint nodes reference items through `ExtraData.RowName`. The resolution chain is:

```text
D_Talents.ExtraData.RowName
    -> D_WorkshopItems.Item.RowName
    -> D_ItemsStatic.Itemable.RowName
    -> D_Itemable.Icon / DisplayName / Description
```

The generator includes fallback strategies for game-data naming inconsistencies:

- `_Armor_` segment stripping
- `_Helmet_` -> `_Head_` conversion
- `Meta_` prefix handling
- Missing underscores before trailing digits such as `Shengong2` -> `Shengong_2`
- Compound-word joins such as `World_Boss` -> `WorldBoss`

## Links to Wiki Pages

Blueprint and workshop tiles link to the wiki page with their display name. For names without a page, `core.find_pages` in
`lua/TreeCore.lua` looks up the item's internal name in the wiki's [Cargo](https://support.wiki.gg/wiki/Cargo) table `Itemable`.
A tile without any page gets no link. That takes at most two queries per tree. If the first one fails, all tiles link to their
display name. The trees only read from Cargo; they don't store anything in it.

## Wiki Icon Naming

Icons are referenced in wiki markup as `[[File:<name>.png|...]]`. The Lua modules append the `.png` extension; generated data stores only the base name.

### How game icon paths become wiki filenames

The script's `clean_icon_path()` extracts the base name from Unreal asset paths:

| Game data value | Wiki filename |
|----------------|---------------|
| `/Game/Assets/.../T_ITEM_Bone_Chest.T_ITEM_Bone_Chest` | `T_ITEM_Bone_Chest.png` |
| `/Game/Assets/.../ITEM_Fibre.ITEM_Fibre` | `ITEM_Fibre.png` |
| `/Game/Assets/.../Icon_Survival.Icon_Survival` | `Icon_Survival.png` |
| `Texture2D '/Game/.../T_Icon.T_Icon'` | `T_Icon.png` |

Transformation steps:

1. Strip the `Texture2D` prefix and quotes if present.
2. Take the part after the last `/`.
3. Remove the duplicated `.AssetName` suffix.
4. Use the remaining base name and append `.png` in Lua.

### Assumptions

For icons and prospect art to display correctly on the wiki, uploaded files should match the cleaned asset names with `.png` appended.

- Workshop and tech item nodes resolve icons from `D_Itemable.Icon`, unless a direct `D_Talents.Icon` is present.
- Mission cards use `D_Talents.Icon` when a mission has one, otherwise `D_ProspectList.ProspectImage`.
- Talent nodes use the wiki convention `Talent <Display Name>.png`.
- Archetype and tier icons come from `D_TalentArchetypes.Icon`.
- Nodes without a resolved icon fall back to `OrbitalNode_Unlocked_Normal.png`.
- Talent rank badges are hardcoded wiki filenames such as `ICARUS-Talents_Tree-Rank-1.png`.

## Rendering Constants

These values are set in the generator and control how game coordinates translate to CSS pixels:

| View type | Scale factor | Node size (px) |
|-----------|--------------|----------------|
| Player (talents) | 0.45 | 56 |
| Solo | 0.45 | 56 |
| Workshop | 0.40 | 100 |
| Blueprint | 0.50 | 92 |
| Creature | 0.65 | 80 |
| Prospect | 1/3 | 200 |

## Mission Data Checks

`MissionData.lua` is only written when every mission has the data its card needs and every map has a background. If something is missing, the previous file is kept, the other trees are still updated, and the workflow run ends as failed with the reason. The script then exits with code 3.

Run the tests with `python -m pytest tests`. They need [IcarusWiki/Data](https://github.com/IcarusWiki/Data) cloned next to this repo.

## Connection Line Methods

Each tree view has a default routing method from `D_TalentViews.LineMethod`, and individual nodes can override it with `DrawMethodOverride`:

- `YThenX`: vertical trunk from source, then horizontal branch to target
- `XThenY`: horizontal trunk from source, then vertical branch to target
- `ShortestDistance`: straight diagonal line with no merging

Overlapping horizontal or vertical segments are merged to reduce clutter.

## Mobile Behavior

On viewports at or below 768px:

- All tabs/views are unfolded vertically with section headers
- Navigation bars and sidebars are hidden
- Workshop trees are scaled to 50 percent, blueprint trees to 70 percent so their name plates stay readable
- Mission trees are scaled to 65 percent (in `css/shared.css`)
- Talent trees keep their native node sizing
- JS panning is disabled and native scroll takes over

## Remaining Hardcoding

| What | Where | Why it cannot be derived |
|------|-------|--------------------------|
| Rank badge filenames | `lua/TalentTree.lua` | Wiki-uploaded files with custom naming; would need `D_TalentRanks.json` |
| Scale factors and node sizes | `scripts/generate_tree_data.py` | Presentation choices, not raw game data |
| Map backgrounds, colors and difficulty | `scripts/generate_tree_data.py` | Set in the game's interface files, not in its data |
| Mission links that would open a disambiguation page | `scripts/generate_tree_data.py` | Wiki page names, not game data |
| Line widths | `*Tree.lua` | Presentation choices per tree type |
| Talent icon naming convention | `scripts/generate_tree_data.py` | Wiki convention, not game icon paths |
