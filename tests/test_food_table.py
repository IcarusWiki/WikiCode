"""Run with: python -m pytest tests"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "tables")]

import food
from game_data import GameFiles

GAME_FILES = ROOT.parent / "Data" / "InGameFiles"
TEXTS = {
    "BaseFoodRecovery_+": "{0} Food when Consumed", "BaseHealthRecovery_+": "{0} Health when Consumed", "BaseWaterRecovery_+": "{0} Water when Consumed",
    "BaseMaximumStamina_+": "{0} Maximum Stamina", "BaseMaximumHealth_+": "{0} Maximum Health", "BaseStaminaRegen_+%": "{0}% Stamina Regeneration",
    "BaseHealthRegen_+%": "{0}% Health Regeneration", "BaseExperience_+%": "{0}% Experience Gained", "BaseFoodStomachSlots_+": "{0} Slots",
    "BaseMeleeDamage_+%": "{0}% Melee Damage", "BaseInternalTemperatureModification_+": "{0}C to Temperature",
    "Aura_?": " Calms Animals", "BaseSilent_+": "",
}
SLOT = {"BaseFoodStomachSlots_+": 1}


def stats(values):
    return {f'(Value="{name}")': value for name, value in values.items()}


def localized(value):
    return f'NSLOCTEXT("T", "K", "{value}")' if value else ""


def dish(restores=None, effects=None, lifetime=600, spoils=800, tags=(), **modifier):
    return {"restores": {"BaseFoodRecovery_+": 50} if restores is None else restores, "effects": {**SLOT, "BaseMaximumHealth_+": 75} if effects is None else effects,
            "spoils": spoils, "tags": tags, "modifier": {"ModifierLifetime": lifetime, **modifier}}


def build(folder, foods, change=None):
    """foods: list of (display name, dish)"""
    tables = {
        "Items/D_ItemsStatic": [{"Name": f"I{i}", "Itemable": {"RowName": f"N{i}"}, "Consumable": {"RowName": f"C{i}"}, "Decayable": {"RowName": f"D{i}" if d["spoils"] else "None"},
                                 "Manual_Tags": {"GameplayTags": [{"TagName": tag} for tag in d["tags"]]}} for i, (_, d) in enumerate(foods)]
        + [{"Name": "Rock", "Itemable": {"RowName": "None"}, "Consumable": {"RowName": "None"}, "Decayable": {"RowName": "None"}, "Manual_Tags": {"GameplayTags": []}}],
        "Traits/D_Itemable": [{"Name": f"N{i}", "DisplayName": localized(name)} for i, (name, _) in enumerate(foods)],
        "Traits/D_Consumable": [{"Name": f"C{i}", "Stats": stats(d["restores"]), "Modifier": {"Modifier": {"RowName": f"M{i}"}, **d["modifier"]}} for i, (_, d) in enumerate(foods)],
        "Modifiers/D_ModifierStates": [{"Name": f"M{i}", "GrantedStats": stats(d["effects"])} for i, (_, d) in enumerate(foods)],
        "Traits/D_Decayable": [{"Name": f"D{i}", "SpoilTime": d["spoils"]} for i, (_, d) in enumerate(foods)],
        "Stats/D_Stats": [{"Name": name, "PositiveDescription": localized(value and "+" + value), "NegativeDescription": localized(value and "-" + value)} for name, value in TEXTS.items()],
    }
    if change:
        change(tables)
    for name, rows in tables.items():
        (folder / name).parent.mkdir(exist_ok=True)
        (folder / f"{name}.json").write_text(json.dumps({"Defaults": {}, "Rows": rows}), encoding="utf-8")
    return food.build(GameFiles(folder))


def names(table):
    return [row[0] for row in table["rows"]]


def test_a_food_with_everything(tmp_path):
    effects = {**SLOT, "BaseMaximumStamina_+": 125, "BaseMaximumHealth_+": 75, "BaseStaminaRegen_+%": 25, "BaseHealthRegen_+%": 50, "BaseExperience_+%": 5, "BaseMeleeDamage_+%": 10}
    table = build(tmp_path, [("Jerky", dish({"BaseFoodRecovery_+": 200, "BaseHealthRecovery_+": 30}, effects, lifetime=1200, spoils=6000))])
    assert table["rows"] == [["Jerky", ["+200 Food", "+30 Health"], "+200", "1200s", "6000s", "+125", "+25%", "+75", "+50%", "+5%", ["+10% Melee Damage"]]]


def test_columns_are_those_of_the_article(tmp_path):
    table = build(tmp_path, [("Jerky", dish())])
    assert [column["label"] for column in table["columns"]] == [
        "FOOD ITEM", "RESTORES", "COMBINED +MAX", "BUFF DURATION", "SPOIL TIME", "MAX STAMINA", "STAMINA REGEN %", "MAX HEALTH", "HEALTH REGEN %", "EXP GAIN %", "MISCELLANEOUS"]
    assert [column["type"] for column in table["columns"]] == ["item", "lines", *["text"] * 8, "lines"]
    assert [column.get("sort") for column in table["columns"]] == [None, *["number"] * 9, None]
    assert table["class"] == "sticky-col-table" and table["align"] == "center"


def test_missing_effects_and_negative_ones(tmp_path):
    table = build(tmp_path, [("Slop", dish({"BaseFoodRecovery_+": 15, "BaseHealthRecovery_+": -20}, {**SLOT, "BaseMaximumStamina_+": -5, "BaseMeleeDamage_+%": -10}, spoils=0))])
    assert table["rows"] == [["Slop", ["+15 Food", "-20 Health"], "-5", "600s", "", "-5", "+0%", "+0", "+0%", "+0%", ["-10% Melee Damage"]]]


def test_temperature_is_stored_times_100(tmp_path):
    assert build(tmp_path, [("Soup", dish(effects={**SLOT, "BaseInternalTemperatureModification_+": 1000}))])["rows"][0][-1] == ["+10C to Temperature"]


def test_effect_whose_text_has_no_number(tmp_path):
    assert build(tmp_path, [("Soup", dish(effects={**SLOT, "Aura_?": 1}))])["rows"][0][-1] == ["+ Calms Animals"]


def test_sorted_by_name(tmp_path):
    assert names(build(tmp_path, [("Zucchini", dish()), ("apple", dish()), ("Bread", dish())])) == ["apple", "Bread", "Zucchini"]


@pytest.mark.parametrize("left_out", [
    dish(tags=["Item.AnimalFeed"]), dish(tags=["FieldGuide.BlackList"]), dish(tags=["Item.Deployable.Food"]), dish(effects={}), dish({}, {"BaseMeleeDamage_+%": 5}),
    dish({"BaseHealthRecovery_+": 30}, {"BaseMeleeDamage_+%": 5})])
def test_not_a_food_with_an_effect(tmp_path, left_out):
    assert names(build(tmp_path, [("Jerky", dish()), ("Other", left_out)])) == ["Jerky"]


@pytest.mark.parametrize("kept", [dish({}), dish(effects={"BaseMeleeDamage_+%": 5}), dish({"BaseWaterRecovery_+": 5}, {"BaseMeleeDamage_+%": 5}), dish(tags=["Item.Consumable.Food.Raw"])])
def test_food_with_an_effect(tmp_path, kept):
    assert names(build(tmp_path, [("Jerky", dish()), ("Other", kept)])) == ["Jerky", "Other"]


def test_unreleased_food_is_left_out(tmp_path):
    assert names(build(tmp_path, [("Jerky", dish()), ("[DNT] Cake", dish())])) == ["Jerky"]


@pytest.mark.parametrize("foods, message", [
    ([("", dish())], "I0 has no name"),
    ([("Jerky", dish()), ("Jerky", dish())], "Jerky"),
    ([("Jerky", dish(ModifierEffectiveness=50))], "I0.*ModifierEffectiveness"),
    ([("Jerky", dish(lifetime="600"))], "ModifierLifetime of I0"),
    ([("Jerky", dish(lifetime=0))], "I0.*ModifierLifetime"),
    ([("Jerky", dish(spoils="800"))], "SpoilTime of D0"),
    ([("Jerky", dish(effects={**SLOT, "BaseMaximumHealth_+": "75"}))], "BaseMaximumHealth"),
    ([("Jerky", dish(effects={**SLOT, "BaseMaximumHealth_+": True}))], "BaseMaximumHealth"),
    ([("Jerky", dish(effects={**SLOT, "BaseNew_+": 5}))], "BaseNew"),
    ([("Jerky", dish(effects={**SLOT, "BaseSilent_+": 5}))], "BaseSilent"),
])
def test_unexpected_data_stops(tmp_path, foods, message):
    with pytest.raises(ValueError, match=message):
        build(tmp_path, foods)


@pytest.mark.parametrize("table, column", [
    ("Items/D_ItemsStatic", "Consumable"), ("Items/D_ItemsStatic", "Itemable"), ("Items/D_ItemsStatic", "Decayable"), ("Items/D_ItemsStatic", "Manual_Tags"),
    ("Traits/D_Itemable", "DisplayName"), ("Traits/D_Consumable", "Stats"), ("Traits/D_Consumable", "Modifier"), ("Modifiers/D_ModifierStates", "GrantedStats"),
    ("Traits/D_Decayable", "SpoilTime"), ("Stats/D_Stats", "PositiveDescription")])
def test_renamed_column_stops(tmp_path, table, column):
    def rename(tables):
        for row in tables[table]:
            row["Renamed"] = row.pop(column)
    with pytest.raises(ValueError, match=column):
        build(tmp_path, [("Jerky", dish())], rename)


@pytest.mark.parametrize("stat", ["BaseMaximumHealth_+", "BaseFoodStomachSlots_+", "BaseFoodRecovery_+"])
def test_renamed_stat_stops(tmp_path, stat):
    def rename(tables):
        next(row for row in tables["Stats/D_Stats"] if row["Name"] == stat)["Name"] = "Renamed"
    with pytest.raises(ValueError, match=stat.split("_")[0]):
        build(tmp_path, [("Jerky", dish({}, SLOT))], rename)


@pytest.mark.parametrize("table", ["Traits/D_Itemable", "Traits/D_Consumable", "Modifiers/D_ModifierStates", "Traits/D_Decayable"])
def test_missing_row_stops(tmp_path, table):
    with pytest.raises(ValueError, match="I0"):
        build(tmp_path, [("Jerky", dish())], lambda tables: tables[table].clear())


def test_statistic_in_another_format_stops(tmp_path):
    def change(tables):
        tables["Modifiers/D_ModifierStates"][0]["GrantedStats"] = {"BaseMaximumHealth_+": 5}
    with pytest.raises(ValueError, match="BaseMaximumHealth"):
        build(tmp_path, [("Jerky", dish())], change)


@pytest.mark.skipif(not GAME_FILES.is_dir(), reason="needs IcarusWiki/Data next to this repo")
def test_real_game_files():
    rows = {row[0]: row[1:] for row in food.build(GameFiles(GAME_FILES))["rows"]}
    assert rows["White Jerky"] == [["+200 Food", "+30 Health"], "+200", "1200s", "6000s", "+75", "+0%", "+125", "+50%", "+0%", ["+15% Exposure Resistance", "-25% Food Consumption"]]
    assert "Omni Animal Feed" not in rows and "Carrot Cake" not in rows and "Carrot Cake Piece" in rows
