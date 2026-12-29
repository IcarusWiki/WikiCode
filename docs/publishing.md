# Publishing to the wiki

The organization's bot publishes everything. The repository holds the true version of these pages: edits made on the wiki are overwritten.

| Workflow | Publishes | Starts |
|----------|-----------|--------|
| Update Generated Data | Nothing itself. Makes `generated/` from [IcarusWiki/Data](https://github.com/IcarusWiki/Data) and commits it | After a game update, or by hand |
| Publish Lua Data | `generated/` | By itself when `generated/` changes on `main`, or by hand |
| Publish Lua JS CSS | Everything else in the list below | By hand |

So a change to `generated/` on `main` is live within minutes. Browsers can keep an old gadget script for up to an hour; Ctrl+F5 loads the new one.

## Which file goes to which page

| Local file | Wiki page |
|-----------|-----------|
| `lua/TreeCore.lua` | [Module:TreeCore](https://icarus.wiki.gg/wiki/Module:TreeCore) |
| `css/shared.css` | [MediaWiki:Gadgets/treeCore/main.css](https://icarus.wiki.gg/wiki/MediaWiki:Gadgets/treeCore/main.css) |
| `gadgets/treeCore.js` | [MediaWiki:Gadgets/treeCore/main.js](https://icarus.wiki.gg/wiki/MediaWiki:Gadgets/treeCore/main.js) |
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
| `gadgets/bioLab.js`, `gadgets/bioLab.json` | `MediaWiki:Gadgets/bioLab/main.js`, `MediaWiki:Gadgets/bioLab` |
| `lua/CreatureSound.lua`, `css/creature-sound.css` | `Module:CreatureSound`, `Module:CreatureSound/styles.css` |
| `generated/CreatureSoundData.lua` | `Module:CreatureSound/Data`, as listed in `tables/tables.json` |

`MediaWiki:Common.js` and the wiki's other gadgets are edited on the wiki, not here.

## Adding a page

1. Add the file to the workflow with `--map "file=page"`, and to the list above. A test compares the two.
2. The publisher stops at a page that doesn't exist, so that a typo doesn't create one. For a new page, add `--allow-create` with its title.

Tables need neither step: every page in `tables/tables.json` is published, and created if it's missing. See [tables.md](tables.md).
