#!/usr/bin/env python3
"""
Generate generated/OreDistributionData.lua: how often each ore occurs in the game's ore lists.

Every ore node on a map names one of these lists, for example Elysium_Tundra_Caves.
Module:OreDistribution shows them on the wiki.

Usage:
    python scripts/generate_ore_data.py --in-dir ../Data/InGameFiles --out-dir ./generated
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from generate_tree_data import lua_string, parse_nsloctext

OUT_FILE = "OreDistributionData.lua"

# The lists of the maps on the wiki. The game files can already hold lists of maps that aren't released yet;
# add a map's prefix here when the wiki gets the map.
LIST_PREFIXES = ("Conifer_", "Desert_", "Arctic_", "Prometheus_", "Elysium_", "Underwater")


def load_rows(game_files: Path, path: str) -> dict[str, dict]:
    table = json.loads((game_files / path).read_text(encoding="utf-8"))
    return {row["Name"]: row for row in table["Rows"]}


def read_ore_names(game_files: Path) -> dict[str, str]:
    """Return the display name of the item that each kind of ore node gives."""
    nodes = load_rows(game_files, "World/D_VoxelSetupData.json")
    templates = load_rows(game_files, "Items/D_ItemTemplate.json")
    statics = load_rows(game_files, "Items/D_ItemsStatic.json")
    itemables = load_rows(game_files, "Traits/D_Itemable.json")

    def follow(rows: dict[str, dict], name: str, field: str) -> str:
        return rows.get(name, {}).get(field, {}).get("RowName", "")

    names = {}
    for node in nodes:
        static = follow(templates, follow(nodes, node, "ResourceType"), "ItemStaticData")
        itemable = itemables.get(follow(statics, static, "Itemable"), {})
        names[node] = parse_nsloctext(itemable.get("DisplayName", ""))
    return names


def read_ore_lists(game_files: Path) -> dict[str, list[tuple[str, float]]]:
    """Return each list's ores with their weights, most frequent first. Normal and dense nodes are added up."""
    names = read_ore_names(game_files)
    lists = {}
    for list_name, row in load_rows(game_files, "World/D_VoxelDistributionRegion.json").items():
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


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate the ore distribution data for the wiki.")
    parser.add_argument("--in-dir", type=Path, required=True, help="The InGameFiles folder of IcarusWiki/Data")
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        text = lua_module(read_ore_lists(args.in_dir))
    except (OSError, ValueError, KeyError) as exc:
        print(f"::error::The ore distribution was not updated: {exc}", file=sys.stderr)
        return 1
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / OUT_FILE).write_text(text, encoding="utf-8", newline="\n")
    print(f"Wrote {args.out_dir / OUT_FILE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
