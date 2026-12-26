"""How often each ore occurs in the game's ore lists, for Module:OreDistribution.

Every ore node on a map names one of these lists, for example Elysium_Tundra_Caves.
"""

from __future__ import annotations

import re

from game_data import GameFiles
from generate_tree_data import lua_string, parse_nsloctext

# The lists of the maps on the wiki. The game files can already hold lists of maps that aren't released yet;
# add a map's prefix here when the wiki gets the map.
LIST_PREFIXES = ("Conifer_", "Desert_", "Arctic_", "Prometheus_", "Elysium_", "Underwater")


def read_ore_names(game: GameFiles) -> dict[str, str]:
    """Return the display name of the item that each kind of ore node gives."""
    nodes = game.rows("World/D_VoxelSetupData.json")
    templates = game.rows("Items/D_ItemTemplate.json")
    statics = game.rows("Items/D_ItemsStatic.json")
    itemables = game.rows("Traits/D_Itemable.json")

    def follow(rows: dict[str, dict], name: str, field: str) -> str:
        return rows.get(name, {}).get(field, {}).get("RowName", "")

    names = {}
    for node in nodes:
        static = follow(templates, follow(nodes, node, "ResourceType"), "ItemStaticData")
        itemable = itemables.get(follow(statics, static, "Itemable"), {})
        names[node] = parse_nsloctext(itemable.get("DisplayName", ""))
    return names


def read_ore_lists(game: GameFiles) -> dict[str, list[tuple[str, float]]]:
    """Return each list's ores with their weights, most frequent first. Normal and dense nodes are added up."""
    names = read_ore_names(game)
    lists = {}
    for list_name, row in game.rows("World/D_VoxelDistributionRegion.json").items():
        if not list_name.startswith(LIST_PREFIXES):
            continue
        weights: dict[str, float] = {}
        for key, weight in row.get("VoxelDistribution", {}).items():
            if not weight:
                continue
            # Looks like (RowName="Lithium_Ore_Dense",DataTableName="D_VoxelSetupData")
            match = re.search(r'RowName="([^"]+)"', key)
            node = match[1] if match else key
            if not names.get(node):
                raise ValueError(f"No item name for ore node {node} in list {list_name}")
            weights[names[node]] = weights.get(names[node], 0) + weight
        if not weights:
            raise ValueError(f"List {list_name} has no ores")
        lists[list_name] = sorted(weights.items(), key=lambda entry: (-entry[1], entry[0]))
    if not lists:
        raise ValueError("Found no ore lists of the known maps")
    return lists


def check_maps(lists: dict) -> None:
    """Stop if a map has no lists any more, as the articles name them. The game may have renamed them."""
    if missing := [prefix for prefix in LIST_PREFIXES if not any(name.startswith(prefix) for name in lists)]:
        raise ValueError(f"No ore lists start with {', '.join(missing)}. Did the game rename them?")


def lua_module(lists: dict[str, list[tuple[str, float]]]) -> str:
    lines = [
        "-- Auto-generated from game data by scripts/generate_ore_data.py",
        "-- Do not edit manually. Re-run the script to update.",
        "local data = {}",
        "",
        "-- Ores with their weights. An ore's chance is its weight divided by the sum of the list.",
        "data.lists = {",
    ]
    for name, ores in sorted(lists.items()):
        entries = ", ".join(f"{{ {lua_string(ore)}, {weight:g} }}" for ore, weight in ores)
        lines.append(f"    [{lua_string(name)}] = {{ {entries} }},")
    return "\n".join([*lines, "}", "", "return data", ""])


def lua(game: GameFiles) -> str:
    lists = read_ore_lists(game)
    check_maps(lists)
    return lua_module(lists)
