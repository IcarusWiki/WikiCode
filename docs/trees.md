# Trees

Viewers for the talents, creature talents, blueprints, workshop and missions. [Sandbox.wiki](../Sandbox.wiki) shows how a page uses them.

```text
InGameFiles/                    game files, from IcarusWiki/Data
        |
scripts/generate_tree_data.py   reads and checks them
        |
generated/*Data.lua             positions, texts and connections
        |
lua/*Tree.lua                   build the HTML
        |
css/*.css                       layout, theme colors, small screens
        |
gadgets/treeCore.js             tabs, hover boxes, lines, search, moving the view
```

The shared CSS and JS are loaded as a MediaWiki gadget (`treeCore`) on all pages. Tree-specific CSS is loaded with TemplateStyles only when the corresponding Lua module is invoked.

## Lua modules

| File | Purpose |
|------|---------|
| `lua/TreeCore.lua` | Shared utilities: canvas creation, node positioning, SVG connection fallback, wiki page lookup, search box, hover box data, string helpers |
| `lua/TalentTree.lua` | Talent tree renderer with top-bar tabs, talents/solo mode toggle, rank badges, level counters, and rich JSON tooltips |
| `lua/AnimalTalentTree.lua` | Animal talent renderer using the same talent presentation patterns |
| `lua/WorkshopTree.lua` | Workshop tree renderer with sidebar navigation and wiki page links |
| `lua/MissionTree.lua` | Mission tree renderer that follows the in-game mission menu: map selection, mission cards, zoom and search |
| `lua/TechTree.lua` | Blueprint tree renderer with tier tab bar (Tier 1-5) |

## Generated data

| File | Contents |
|------|----------|
| `TalentData.lua` | `tab_order`, `views`, `nodes`, `connections` |
| `AnimalTalentData.lua` | `animal_order`, `animals`, `lookup`, `nodes`, `connections` |
| `WorkshopData.lua` | `category_order`, `categories`, `nodes`, `connections` |
| `MissionData.lua` | `region_order`, `regions`, `nodes` (including card sizes and prospect metadata), `connections` |
| `TechData.lua` | `tier_order`, `tiers`, `nodes`, `connections` |

## Styles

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

## JavaScript

`gadgets/treeCore.js` provides:

- Tab/sidebar switching for workshop, mission, and blueprint trees, plus talent tabs and modes
- Hover boxes: blueprints show what they unlock and where they're crafted, workshop items show their costs, talents show their levels
- Search in the blueprint, workshop, talent and mission trees, by name and by what a blueprint set unlocks
- SVG connection drawing from `data-iww-tree-connections`
- Drag-to-pan on `.iww-tree-content-area`
- Mission tree zoom (two levels)
- Mobile behavior: workshop nodes are scaled to 50 percent, blueprint nodes to 70 percent and mission cards to 65 percent on small viewports; talent trees keep their native sizing; JS panning is disabled so native scrolling takes over

Its tests need Node: `node --test tests/treeCore.test.js` (`pytest` runs them too).

## Using an installed game

`scripts/generate_tree_data.py` reads `InGameFiles/` in this folder unless `--in-dir` says otherwise. `scripts/rebuild_ingamefiles.py` clears that folder
and extracts the installed `data.pak` into it, with the same directories as in the archive. Git ignores the folder.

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

## Game data files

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
