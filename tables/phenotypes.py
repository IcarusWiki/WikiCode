"""The chance of each phenotype of every creature that has them, for the article Phenotypes."""

from __future__ import annotations

from game_data import GameFiles, field, is_unreleased, text


def creature_name(game: GameFiles, mount: dict) -> str:
    """Return the game's text with the creature's name, not translated into plain text yet."""
    row = mount
    for column, table in (("AISetup", "AI/D_AISetup.json"), ("CreatureType", "AI/D_AICreatureType.json")):
        target = field(row, column)["RowName"]
        rows = game.rows(table)
        if target not in rows:
            raise ValueError(f"{mount['Name']} names {target}, which isn't in {table}")
        row = rows[target]
    return field(row, "CreatureName")


def wild_weights(mount: dict) -> list[float]:
    """Return the weight of each variation, 0 if the game never picks it by itself."""
    weights = []
    for number, variation in enumerate(field(mount, "Variations")):
        variation = {"Name": f"Variation {number} of {mount['Name']}", **variation}
        weight, can_be_selected = field(variation, "Weighting"), field(variation, "bCanBeSelected")
        if type(weight) not in (int, float) or weight < 0:
            raise ValueError(f"{variation['Name']} has the Weighting {weight!r}, which isn't a weight")
        if type(can_be_selected) is not bool:
            raise ValueError(f"{variation['Name']} has {can_be_selected!r} in bCanBeSelected instead of true or false")
        weights.append(weight if can_be_selected else 0)
    return weights


def build(game: GameFiles) -> dict:
    chances: dict[str, list[str]] = {}
    for mount_id, mount in game.rows("AI/D_Mounts.json").items():
        weights = wild_weights(mount)
        if sum(weight > 0 for weight in weights) < 2:
            continue  # always looks the same; the game often prepares variations before it switches them on
        game_name = creature_name(game, mount)
        if is_unreleased(game_name):
            continue
        name = text(game_name)
        if not name:
            raise ValueError(f"{mount_id} has no name")
        if name in chances:
            raise ValueError(f"Two creatures with phenotypes are called {name}")
        chances[name] = [f"{weight / sum(weights):.2%}" if weight else "" for weight in weights]
        while not chances[name][-1]:
            chances[name].pop()

    count = max(map(len, chances.values()), default=0)
    return {
        "columns": [{"label": "Creature", "type": "creature"}, *({"label": str(number), "type": "text"} for number in range(count))],
        "rows": [[name, *entries, *[""] * (count - len(entries))] for name, entries in sorted(chances.items())],
    }
