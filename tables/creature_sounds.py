"""The sound file of each creature's article, for the button in the infoboxes.

AssetSync renders the same sounds from the game and uploads them under these file names.
"""

from __future__ import annotations

from game_data import GameFiles, asset, field, is_unreleased, text
from generate_tree_data import lua_string

# Articles whose title differs from the name in the game's bestiary.
ARTICLES = {
    "Hammerhead": "Hammerhead Slug",
    "Lava Broodlings": "Lava Broodling",
    "Mammoth": "Woolly Mammoth",
}


def build(game: GameFiles) -> dict[str, str]:
    """Return the sound file by article title."""
    files: dict[str, str] = {}
    for creature_id, creature in game.rows("Bestiary/D_BestiaryData.json").items():
        sound = creature.get("CreatureSound", "None")
        game_name = field(creature, "CreatureName")
        if sound == "None" or is_unreleased(game_name):
            continue
        name, event = text(game_name), asset(sound)
        if not name:
            raise ValueError(f"{creature_id} has no name")
        if not event:
            raise ValueError(f"{creature_id} has the sound {sound!r}, which isn't a path to a sound")
        article, file = ARTICLES.get(name, name), f"{event}.ogg"
        if files.setdefault(article, file) != file:
            raise ValueError(f"Two creatures called {article} have different sounds")
    if not files:
        raise ValueError("The bestiary has no creature with a sound. Did the game rename CreatureSound?")
    return dict(sorted(files.items()))


def lua(game: GameFiles) -> str:
    entries = "".join(f"    [{lua_string(article)}] = {lua_string(file)},\n" for article, file in build(game).items())
    return (
        "-- Auto-generated from game data by tables/creature_sounds.py\n"
        "-- Do not edit manually. Re-run the script to update.\n"
        f"return {{\n{entries}}}\n"
    )
