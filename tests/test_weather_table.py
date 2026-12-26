"""Run with: python -m pytest tests"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "tables")]

import weather
from game_data import GameFiles

GAME_FILES = ROOT.parent / "Data" / "InGameFiles"
ALL_MAPS = ["Olympus", "Styx", "Prometheus", "Elysium"]


def loc(value):
    return f'NSLOCTEXT("T", "K", "{value}")' if value else ""


def storm(name, groups, tier=1, length=340, picture="Winds_Light"):
    return {"WeatherName": loc(name), "Tier": tier, "DurationSeconds": length,
            "BiomeGroups": [{"RowName": group} for group in groups],
            "WeatherImage": f"Texture2D'/Game/UI/{picture}.{picture}'" if picture else "None"}


def build(folder, storms, pool=None, groups=None, change=None):
    """groups: names of further biome groups with the display names of their regions."""
    groups = {"Pro_Swamp": ["Mosswood"], "Pro_Volcanic": ["Lava Flows"], "Olympus_Conifer": ["Forest"], **(groups or {})}
    tables = {
        "D_WeatherEvents": [{"Name": key, **value} for key, value in storms.items()],
        "D_WeatherPools": [{"Name": "All_Weather", "WeatherEvents": [{"Event": {"RowName": key}} for key in pool or storms]}],
        "D_WeatherBiomeGroups": [{"Name": g, "AvaliableBiomes": [{"RowName": f"{g}_{i}"} for i in range(len(r))]} for g, r in groups.items()],
        "D_WeatherTierIcon": [{"Name": f"Tier{i}", "TierIcon": f"/Game/UI/WeatherTier{i}.WeatherTier{i}"} for i in range(7)],
    }
    regions = [{"Name": f"{g}_{i}", "DisplayName": loc(name)} for g, r in groups.items() for i, name in enumerate(r)]
    if change:
        change(tables, regions)
    for path, rows in [(f"Weather/{name}.json", rows) for name, rows in tables.items()] + [("Prospects/D_Biomes.json", regions)]:
        (folder / path).parent.mkdir(parents=True, exist_ok=True)
        (folder / path).write_text(json.dumps({"Defaults": {}, "Rows": rows}), encoding="utf-8")
    return weather.build(GameFiles(folder))


def test_same_storm_in_two_biomes_is_one_row(tmp_path):
    table = build(tmp_path, {"A": storm("Acid", ["Pro_Volcanic"]), "B": storm("Acid", ["Pro_Swamp", "Olympus_Conifer"])})
    assert table["rows"] == [["Acid", ["Forest", "Swamp", "Volcanic"], ["Olympus", "Prometheus"], 340, 1, "WeatherTier1.png"]]


def test_same_name_with_other_length_stays_apart(tmp_path):
    table = build(tmp_path, {"A": storm("Acid", ["Pro_Swamp"], length=5), "B": storm("Acid", ["Pro_Swamp"], length=4)})
    assert [row[3] for row in table["rows"]] == [4, 5]


def test_sorted_by_tier_then_name(tmp_path):
    table = build(tmp_path, {"A": storm("B", ["Pro_Swamp"], 2), "B": storm("A", ["Pro_Swamp"], 2), "C": storm("Z", ["Pro_Swamp"], 0)})
    assert [row[0] for row in table["rows"]] == ["Z", "A", "B"]


def test_storm_without_biome_is_left_out(tmp_path):
    assert [row[0] for row in build(tmp_path, {"A": storm("Hail", []), "B": storm("Rain", ["Pro_Swamp"])})["rows"]] == ["Rain"]


def test_only_storms_of_the_pool(tmp_path):
    table = build(tmp_path, {"A": storm("Tutorial", ["Pro_Swamp"]), "B": storm("Rain", ["Pro_Swamp"])}, pool=["B"])
    assert [row[0] for row in table["rows"]] == ["Rain"]


def test_unknown_group_stops(tmp_path):
    with pytest.raises(ValueError, match="New_Jungle.*Rain"):
        build(tmp_path, {"A": storm("Rain", ["New_Jungle"])}, groups={"New_Jungle": ["[DNT] Beach", "Deep Jungle"]})


def test_unreleased_group_is_ignored(tmp_path):
    table = build(tmp_path, {"A": storm("Rain", ["Ark_Coast", "Pro_Swamp"]), "B": storm("Mist", ["Ark_Coast"])}, groups={"Ark_Coast": ["[DNT] Ark Coast"]})
    assert [row[:3] for row in table["rows"]] == [["Rain", ["Swamp"], ["Prometheus"]]]


def test_storm_marked_as_unreleased_is_left_out(tmp_path):
    table = build(tmp_path, {"A": storm("[DNT] Fire Rain", ["Pro_Swamp"]), "B": storm("Rain", ["Pro_Swamp"])})
    assert [row[0] for row in table["rows"]] == ["Rain"]


def test_game_default_for_no_biome_is_left_out(tmp_path):
    table = build(tmp_path, {"A": storm("Hail", ["NoBiome"]), "B": storm("Rain", ["Pro_Swamp"])}, groups={"NoBiome": ["Default (No Biome)"]})
    assert [row[0] for row in table["rows"]] == ["Rain"]


def rename(rows, column):
    for row in rows:
        row["Renamed"] = row.pop(column)


@pytest.mark.parametrize("change, message", [
    (lambda tables, regions: rename(regions, "DisplayName"), "DisplayName"),
    (lambda tables, regions: regions.clear(), "New_Jungle_0"),
    (lambda tables, regions: tables["D_WeatherBiomeGroups"].clear(), "New_Jungle"),
    (lambda tables, regions: rename(tables["D_WeatherBiomeGroups"], "AvaliableBiomes"), "AvaliableBiomes"),
    (lambda tables, regions: rename(tables["D_WeatherEvents"], "Tier"), "Tier"),
    (lambda tables, regions: rename(tables["D_WeatherEvents"], "BiomeGroups"), "BiomeGroups"),
    (lambda tables, regions: rename(tables["D_WeatherTierIcon"], "TierIcon"), "TierIcon"),
    (lambda tables, regions: tables["D_WeatherTierIcon"][1].update(TierIcon="None"), "tier 1"),
    (lambda tables, regions: tables["D_WeatherTierIcon"].clear(), "tier 1"),
])
def test_changed_game_files_stop(tmp_path, change, message):
    with pytest.raises(ValueError, match=message):
        build(tmp_path, {"A": storm("Rain", ["Pro_Swamp"] if "ier" in message or message == "BiomeGroups" else ["New_Jungle"])},
              groups={"New_Jungle": ["Deep Jungle"]}, change=change)


@pytest.mark.parametrize("bad", [{"name": ""}, {"name": "Rain", "picture": ""}])
def test_empty_name_or_picture_stops(tmp_path, bad):
    with pytest.raises(ValueError, match="Rain_1"):
        build(tmp_path, {"Rain_1": storm(groups=["Pro_Swamp"], **bad)})


def test_pictures_differ_by_biome(tmp_path):
    table = build(tmp_path, {"A": storm("Acid", ["Pro_Volcanic"], picture="V"), "B": storm("Acid", ["Pro_Swamp"], picture="S")})
    assert table["pictures"] == {"Swamp": [["S.png", ["Acid"]]], "Volcanic": [["V.png", ["Acid"]]]}


def test_picture_appears_once_with_all_its_storms(tmp_path):
    table = build(tmp_path, {"A": storm("Gale", ["Pro_Swamp"], 4), "B": storm("Breeze", ["Pro_Swamp"], 0), "C": storm("Rain", ["Pro_Swamp"], 2, picture="Rain")})
    assert table["pictures"]["Swamp"] == [["Winds_Light.png", ["Breeze", "Gale"]], ["Rain.png", ["Rain"]]]


@pytest.mark.skipif(not GAME_FILES.is_dir(), reason="needs IcarusWiki/Data next to this repo")
def test_real_game_files():
    table = weather.build(GameFiles(GAME_FILES))
    rows = {row[0]: row for row in table["rows"]}
    assert [column["label"] for column in table["columns"]] == ["Storm", "Biome", "Map", "Length in Seconds", "Tier", ""]
    assert rows["Severe Winds"] == ["Severe Winds", ["Forest", "Grasslands", "Tundra"], ALL_MAPS, 470, 5, "WeatherTier5.png"]
    assert rows["Desert Winds"][2] == ["Olympus", "Styx", "Elysium"]
    assert not any("Hail" in name for name in rows)
    shown = {name for biome in ("Arctic", "Desert", "Forest", "Swamp", "Volcanic") for _, names in table["pictures"][biome] for name in names}
    assert shown == set(rows)  # the article has pictures of these five biomes
