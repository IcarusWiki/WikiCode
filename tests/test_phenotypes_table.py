"""Run with: python -m pytest tests"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "tables")]

import phenotypes
from game_data import GameFiles

GAME_FILES = ROOT.parent / "Data" / "InGameFiles"


def look(weight, wild=True):
    return {"Weighting": weight, "bCanBeSelected": wild}


def build(folder, creatures, change=None):
    """creatures: display name -> its variations"""
    names = list(creatures)
    tables = {
        "D_Mounts": [{"Name": f"M{i}", "AISetup": {"RowName": f"S{i}"}, "Variations": creatures[name]} for i, name in enumerate(names)],
        "D_AISetup": [{"Name": f"S{i}", "CreatureType": {"RowName": f"T{i}"}} for i in range(len(names))],
        "D_AICreatureType": [{"Name": f"T{i}", "CreatureName": f'NSLOCTEXT("T", "K", "{name.strip()}")' if name.strip() else ""} for i, name in enumerate(names)],
    }
    if change:
        change(tables)
    (folder / "AI").mkdir()
    for name, rows in tables.items():
        (folder / "AI" / f"{name}.json").write_text(json.dumps({"Defaults": {}, "Rows": rows}), encoding="utf-8")
    return phenotypes.build(GameFiles(folder))


def test_chances_are_shares_of_the_selectable_weights(tmp_path):
    table = build(tmp_path, {"Wolf": [look(75), look(20), look(5), look(900, wild=False)]})
    assert table["rows"] == [["Wolf", "75.00%", "20.00%", "5.00%"]]
    assert [column["label"] for column in table["columns"]] == ["Creature", "0", "1", "2"]
    assert table["columns"][0]["type"] == "creature"


def test_creatures_are_sorted_and_short_rows_filled_up(tmp_path):
    table = build(tmp_path, {"Wolf": [look(1), look(1)], "Moa": [look(2), look(1), look(1)]})
    assert table["rows"] == [["Moa", "50.00%", "25.00%", "25.00%"], ["Wolf", "50.00%", "50.00%", ""]]


def test_phenotype_that_is_switched_off_keeps_its_number_free(tmp_path):
    assert build(tmp_path, {"Wolf": [look(1), look(1, wild=False), look(1)]})["rows"] == [["Wolf", "50.00%", "", "50.00%"]]


@pytest.mark.parametrize("variations", [[], [look(2000)], [look(2000), look(0)], [look(2000), look(50, wild=False)]])
def test_creature_with_one_look_is_left_out(tmp_path, variations):
    assert [row[0] for row in build(tmp_path, {"Wolf": [look(1), look(1)], "Storca": variations})["rows"]] == ["Wolf"]


def test_unreleased_creature_is_left_out(tmp_path):
    table = build(tmp_path, {"Wolf": [look(1), look(1)], "[DNT] Dragon": [look(1), look(1), look(1)]})
    assert [row[0] for row in table["rows"]] == ["Wolf"] and len(table["columns"]) == 3


def test_creature_without_a_name_stops(tmp_path):
    with pytest.raises(ValueError, match="M0 has no name"):
        build(tmp_path, {"": [look(1), look(1)]})


def test_two_creatures_with_the_same_name_stop(tmp_path):
    with pytest.raises(ValueError, match="Wolf"):
        build(tmp_path, {"Wolf": [look(1), look(1)], "Wolf ": [look(1), look(1)]})


@pytest.mark.parametrize("table, column", [
    ("D_Mounts", "Variations"), ("D_Mounts", "AISetup"), ("D_AISetup", "CreatureType"), ("D_AICreatureType", "CreatureName")])
def test_renamed_column_stops(tmp_path, table, column):
    def rename(tables):
        for row in tables[table]:
            row["Renamed"] = row.pop(column)
    with pytest.raises(ValueError, match=column):
        build(tmp_path, {"Wolf": [look(1), look(1)]}, rename)


@pytest.mark.parametrize("column", ["Weighting", "bCanBeSelected"])
def test_renamed_column_of_a_variation_stops(tmp_path, column):
    variations = [look(1), look(1)]
    del variations[1][column]
    with pytest.raises(ValueError, match=f"Wolf.*{column}|M0.*{column}"):
        build(tmp_path, {"Wolf": variations})


@pytest.mark.parametrize("column, value", [("bCanBeSelected", "False"), ("bCanBeSelected", 1), ("Weighting", "50"), ("Weighting", -5), ("Weighting", True)])
def test_unexpected_value_stops(tmp_path, column, value):
    with pytest.raises(ValueError, match=f"Variation 1 of M0.*{column}"):
        build(tmp_path, {"Wolf": [look(1), {**look(1), column: value}]})


@pytest.mark.parametrize("table", ["D_AISetup", "D_AICreatureType"])
def test_missing_row_stops(tmp_path, table):
    with pytest.raises(ValueError, match="M0"):
        build(tmp_path, {"Wolf": [look(1), look(1)]}, lambda tables: tables[table].clear())


@pytest.mark.skipif(not GAME_FILES.is_dir(), reason="needs IcarusWiki/Data next to this repo")
def test_real_game_files():
    rows = {row[0]: row[1:] for row in phenotypes.build(GameFiles(GAME_FILES))["rows"]}
    assert rows["Moa"] == ["89.69%", "2.24%", "2.24%", "2.24%", "1.12%", "1.12%", "1.12%", "0.22%"]
    assert rows["Slinker"][7] == ""  # only the Forced Evolution Virus gives it
