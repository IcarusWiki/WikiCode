"""Run with: python -m pytest tests"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from game_data import GameFiles, asset, field, text, to_lua


def test_rows_get_the_default_values(tmp_path):
    table = {"Defaults": {"Tier": 0, "Name2": "x"}, "Rows": [{"Name": "B", "Tier": 2}, {"Name": "A"}]}
    (tmp_path / "T.json").write_text(json.dumps(table), encoding="utf-8-sig")
    rows = GameFiles(tmp_path).rows("T.json")
    assert list(rows) == ["B", "A"]
    assert rows["B"] == {"Name": "B", "Tier": 2, "Name2": "x"} and rows["A"]["Tier"] == 0


def test_missing_file_is_named(tmp_path):
    with pytest.raises(ValueError, match="Weather/Gone.json"):
        GameFiles(tmp_path).rows("Weather/Gone.json")


def test_broken_file_is_named(tmp_path):
    (tmp_path / "T.json").write_text('{"Rows": ', encoding="utf-8")
    with pytest.raises(ValueError, match="T.json"):
        GameFiles(tmp_path).rows("T.json")


def test_missing_column_is_named():
    with pytest.raises(ValueError, match="Storm_1.*WeatherName"):
        field({"Name": "Storm_1"}, "WeatherName")


def test_text_leaves_out_unreleased():
    assert text('NSLOCTEXT("D", "K", "Viper\\\'s Run")') == "Viper's Run"
    assert text('NSLOCTEXT("D", "K", "[DNT] Beach")') == text('NSLOCTEXT("D", "K", "[DnT] Ark Arctic")') == ""
    assert text("") == ""


def test_unknown_text_format_stops():
    with pytest.raises(ValueError, match="LOCTABLE"):
        text('LOCTABLE("Creatures", "Wolf")')


def test_asset_name():
    assert asset("Texture2D'/Game/UI/Winds_Light.Winds_Light'") == "Winds_Light"
    assert asset("/Game/UI/WeatherTier1.WeatherTier1") == "WeatherTier1"
    assert asset("None") == asset("") == ""


def test_to_lua():
    assert to_lua({"a": ['Viper\'s "Run"', 1, 0.5]}) == '{\n    ["a"] = { "Viper\'s \\"Run\\"", 1, 0.5 },\n}'
    assert to_lua([["x", ["y", "z"]], [True, []]]) == '{\n    { "x", { "y", "z" } },\n    { true, {} },\n}'


def test_to_lua_never_writes_a_broken_file():
    assert to_lua("a\r\x00b\nc") == '"a\\013\\000b\\nc"'
    for number in (float("inf"), float("nan")):
        with pytest.raises(ValueError):
            to_lua(number)
