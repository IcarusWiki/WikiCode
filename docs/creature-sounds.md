# Creature sounds

A button in the corner of a creature's infobox picture plays its sound from the game's bestiary.

| Part | Where |
|------|-------|
| Sound files, `File:UI_BESTIARY_CRE_<NAME>.ogg` | Rendered and uploaded by [IcarusWiki/AssetSync](https://github.com/IcarusWiki/AssetSync) |
| Which article has which sound | `tables/creature_sounds.py` makes `generated/CreatureSoundData.lua` from `Bestiary/D_BestiaryData.json` |
| Button | `lua/CreatureSound.lua` and `css/creature-sound.css` |

The infobox templates call `{{#invoke:CreatureSound|button}}` behind the picture. In an `<infobox>`, which can't hold anything
inside its picture, the call is the default of a row `<data source="creature_sound">` right after `<image>`.

The module finds the sound by the title of the article, and by the main article for a translation such as `Moa/pt-br`.
It shows nothing if the title isn't in the list or the file isn't on the wiki. When the file is uploaded later, the button appears by itself.

If a new creature has no button, compare the title of its article with the name in `generated/CreatureSoundData.lua`.
Where the wiki uses another name than the bestiary, add it to `ARTICLES` in `tables/creature_sounds.py`.

## Order and limits

- `Module:CreatureSound`, its `/Data` and its `/styles.css` must exist before a template calls the module. Otherwise every page with that template shows a script error.
- Browsers that can't play OGG files show no button.
- The button comes from the wiki's AudioButton extension. It can't be reached with the keyboard, and the module can't change that.
- A caption in `Lifeform` (`caption1`) would be partly covered by the button. No creature article had one in December 2026.
