"""Run with: python -m pytest tests"""

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "tables")]

import ores
from game_data import GameFiles

GAME_FILES = ROOT.parent / "Data" / "InGameFiles"


def voxel(name):
    return f'(RowName="{name}",DataTableName="D_VoxelSetupData")'


def write_game_files(folder, distribution, item_name="Iron Ore"):
    tables = {
        "World/D_VoxelDistributionRegion.json": [
            {"Name": name, "VoxelDistribution": {voxel(k): v for k, v in ores_.items()}} for name, ores_ in distribution.items()
        ],
        "World/D_VoxelSetupData.json": [
            {"Name": "Metal_Normal", "ResourceType": {"RowName": "Metal_Ore"}},
            {"Name": "Metal_Dense", "ResourceType": {"RowName": "Metal_Ore"}},
            {"Name": "Coal_Normal", "ResourceType": {"RowName": "Coal_Template"}},
            {"Name": "Random_Normal"},
        ],
        "Items/D_ItemTemplate.json": [
            {"Name": "Metal_Ore", "ItemStaticData": {"RowName": "Metal_Ore"}},
            {"Name": "Coal_Template", "ItemStaticData": {"RowName": "Coal_Ore"}},
        ],
        "Items/D_ItemsStatic.json": [
            {"Name": "Metal_Ore", "Itemable": {"RowName": "Item_Metal_Ore"}},
            {"Name": "Coal_Ore", "Itemable": {"RowName": "Item_Coal_Ore"}},
        ],
        "Traits/D_Itemable.json": [
            {"Name": "Item_Metal_Ore", "DisplayName": f'NSLOCTEXT("D_Itemable", "a", "{item_name}")'},
            {"Name": "Item_Coal_Ore", "DisplayName": 'NSLOCTEXT("D_Itemable", "b", "Coal Ore")'},
        ],
    }
    for path, rows in tables.items():
        file = folder / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps({"Rows": rows}), encoding="utf-8")
    return GameFiles(folder)


def test_adds_up_normal_and_dense_nodes_and_sorts(tmp_path):
    game = write_game_files(tmp_path, {"Elysium_Tundra": {"Coal_Normal": 10, "Metal_Normal": 5, "Metal_Dense": 25}})
    assert ores.read_ore_lists(game) == {"Elysium_Tundra": [("Iron Ore", 30), ("Coal Ore", 10)]}


def test_equal_ores_are_sorted_by_name(tmp_path):
    game = write_game_files(tmp_path, {"Elysium_Tundra": {"Metal_Normal": 5, "Coal_Normal": 5}})
    assert [name for name, _ in ores.read_ore_lists(game)["Elysium_Tundra"]] == ["Coal Ore", "Iron Ore"]


def test_leaves_out_unused_ores_and_lists_of_other_maps(tmp_path):
    game = write_game_files(tmp_path, {
        "Elysium_Tundra": {"Metal_Normal": 5, "Coal_Normal": 0},
        "Arkadia_Tundra": {"Metal_Normal": 5},
        "Exotic_Pool": {"Random_Normal": 5},
    })
    assert ores.read_ore_lists(game) == {"Elysium_Tundra": [("Iron Ore", 5)]}


@pytest.mark.parametrize("distribution, message", [
    ({"Elysium_Tundra": {"Random_Normal": 5}}, "Random_Normal"),
    ({"Elysium_Tundra": {"Unknown_Normal": 5}}, "Unknown_Normal"),
    ({"Elysium_Tundra": {}}, "Elysium_Tundra"),
    ({"Arkadia_Tundra": {"Metal_Normal": 5}}, "no ore lists"),
])
def test_stops_on_data_it_does_not_understand(tmp_path, distribution, message):
    with pytest.raises(ValueError, match=message):
        ores.read_ore_lists(write_game_files(tmp_path, distribution))


def test_stops_if_a_map_has_no_lists_any_more():
    lists = {f"{prefix}Caves": [("Iron Ore", 1)] for prefix in ores.LIST_PREFIXES if prefix != "Elysium_"}
    with pytest.raises(ValueError, match="Elysium_"):
        ores.check_maps(lists)


def test_lua_escapes_names():
    text = ores.lua_module({"Elysium_Tundra": [('Quote " Ore', 2.5)]})
    assert '["Elysium_Tundra"] = { { "Quote \\" Ore", 2.5 } },' in text
    assert text.startswith("-- Auto-generated") and text.endswith("return data\n")


@pytest.mark.skipif(not GAME_FILES.is_dir(), reason="needs IcarusWiki/Data next to this repo")
def test_real_game_files():
    lists = ores.read_ore_lists(GameFiles(GAME_FILES))
    assert lists["Underwater"] == [("Limestone", 25)]
    assert [name for name, _ in lists["Prometheus_Arctic_Caves"]][-3:] == ["Copper Ore", "Platinum Ore", "Titanium Ore"]
    assert not any(name.startswith("Arkadia") for name in lists)
