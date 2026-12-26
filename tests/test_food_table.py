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


def dish(restores=None, effects=None, lifetime=600, spoils=800, tags=(), level="None", source=True, **modifier):
    return {"restores": {"BaseFoodRecovery_+": 50} if restores is None else restores, "effects": {**SLOT, "BaseMaximumHealth_+": 75} if effects is None else effects,
            "spoils": spoils, "tags": tags, "level": level, "source": source, "modifier": {"ModifierLifetime": lifetime, **modifier}}


def build(folder, foods, change=None):
    """foods: list of (display name, dish)"""
    tables = {
        "Items/D_ItemsStatic": [{"Name": f"I{i}", "Itemable": {"RowName": f"N{i}"}, "Consumable": {"RowName": f"C{i}"}, "Decayable": {"RowName": f"D{i}" if d["spoils"] else "None"},
                                 "Manual_Tags": {"GameplayTags": [{"TagName": tag} for tag in d["tags"]]}, "Metadata": {"RequiredFeatureLevel": {"RowName": d["level"]}}} for i, (_, d) in enumerate(foods)]
        + [{"Name": "Rock", "Itemable": {"RowName": "None"}, "Consumable": {"RowName": "None"}, "Decayable": {"RowName": "None"}, "Manual_Tags": {"GameplayTags": []}, "Metadata": {}}],
        "Items/D_ItemTemplate": [{"Name": f"Template{i}", "ItemStaticData": {"RowName": f"I{i}"}} for i in range(len(foods))],
        "Crafting/D_ProcessorRecipes": [{"Name": f"R{i}", "Container": {"Value": "None"}, "Outputs": [{"Element": {"RowName": f"Template{i}"}}]} for i, (_, d) in enumerate(foods) if d["source"]],
        "Items/D_ItemRewards": [{"Name": "None", "Rewards": []}], "MetaWorkshop/D_WorkshopItems": [{"Name": "None", "Item": {"RowName": "None"}}],
        "Quests/D_DynamicQuestRewardItems": [{"Name": "None", "Rewards": []}],
        "Alterations/D_Alterations": [{"Name": "None", "DisplayName": ""}],
        "Alterations/D_AlterationModifiers": [{"Name": "None", "Alteration": {"Value": "None"}, "Modifier": {"RowName": "None"}, "ModifierDuration": 0, "ModifierEffectiveness": 100}],
        "Development/D_FeatureLevels": [{"Name": name, "bEnableForShip": ship, "bEnableForPreview": preview} for name, ship, preview in (
            ("Laika", True, False), ("DisabledAll", True, False), ("Development", False, False), ("ComingSoon", True, True))],
        "Traits/D_Itemable": [{"Name": f"N{i}", "DisplayName": localized(name)} for i, (name, _) in enumerate(foods)],
        "Traits/D_Consumable": [{"Name": f"C{i}", "Stats": stats(d["restores"]), "Modifier": {"Modifier": {"RowName": f"M{i}"}, **d["modifier"]}} for i, (_, d) in enumerate(foods)],
        "Modifiers/D_ModifierStates": [{"Name": f"M{i}", "GrantedStats": stats(d["effects"])} for i, (_, d) in enumerate(foods)],
        "Traits/D_Decayable": [{"Name": f"D{i}", "SpoilTime": d["spoils"], "SpoiledItem": {"RowName": "None"}} for i, (_, d) in enumerate(foods)],
        "Stats/D_Stats": [{"Name": name, "PositiveDescription": localized(value and "+" + value), "NegativeDescription": localized(value and "-" + value),
                           "DisplayOperations": [{"Operation": "Division", "Value": 100}] if "Temperature" in name else []} for name, value in TEXTS.items()],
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


@pytest.mark.parametrize("operations, shown", [
    ([], "+1234567C"), ([("Division", 1000)], "+1234.567C"), ([("Multiply", 2)], "+2469134C"), ([("Addition", 1), ("Division", 2)], "+617284C")])
def test_units_come_from_the_game(tmp_path, operations, shown):
    def change(tables):
        row = next(row for row in tables["Stats/D_Stats"] if "Temperature" in row["Name"])
        row["DisplayOperations"] = [{"Operation": name, "Value": value} for name, value in operations]
    table = build(tmp_path, [("Soup", dish(effects={**SLOT, "BaseInternalTemperatureModification_+": 1234567}))], change)
    assert table["rows"][0][-1] == [shown + " to Temperature"]


def test_units_also_apply_to_the_columns(tmp_path):
    def change(tables):
        next(row for row in tables["Stats/D_Stats"] if row["Name"] == "BaseMaximumHealth_+")["DisplayOperations"] = [{"Operation": "Division", "Value": 10}]
    row = build(tmp_path, [("Soup", dish(effects={**SLOT, "BaseMaximumHealth_+": 750, "BaseMaximumStamina_+": 5}))], change)["rows"][0]
    assert (row[2], row[7]) == ("+80", "+75")


def test_unknown_unit_stops(tmp_path):
    def change(tables):
        next(row for row in tables["Stats/D_Stats"] if row["Name"] == "BaseMaximumHealth_+")["DisplayOperations"] = [{"Operation": "Root", "Value": 2}]
    with pytest.raises(ValueError, match="BaseMaximumHealth.*Root"):
        build(tmp_path, [("Soup", dish())], change)


@pytest.mark.parametrize("level, listed", [("Laika", True), ("None", True), ("Development", False), ("ComingSoon", False), ("DisabledAll", False)])
def test_feature_level(tmp_path, level, listed):
    assert ("Cake" in names(build(tmp_path, [("Jerky", dish()), ("Cake", dish(level=level))]))) == listed


def test_item_without_metadata_is_live(tmp_path):
    table = build(tmp_path, [("Jerky", dish()), ("Bread", dish())], lambda tables: tables["Items/D_ItemsStatic"][0].pop("Metadata"))
    assert names(table) == ["Bread", "Jerky"]


def test_unknown_feature_level_stops(tmp_path):
    with pytest.raises(ValueError, match="I0.*NewLevel"):
        build(tmp_path, [("Jerky", dish(level="NewLevel"))])


def test_food_that_nothing_gives_is_left_out(tmp_path, capsys):
    assert names(build(tmp_path, [("Jerky", dish()), ("Fish Roll", dish(source=False))])) == ["Jerky"]
    assert "Fish Roll" in capsys.readouterr().out


@pytest.mark.parametrize("table, row", [
    ("Items/D_ItemRewards", {"Rewards": [{"Item": {"RowName": "template1"}}]}), ("Quests/D_DynamicQuestRewardItems", {"Rewards": [{"Item": {"RowName": "Template1"}}]}),
    ("MetaWorkshop/D_WorkshopItems", {"Item": {"RowName": "Template1"}}), ("Traits/D_Decayable", {"SpoiledItem": {"RowName": "Template1"}}),
    ("Crafting/D_ProcessorRecipes", {"Container": {"Value": "None"}, "Outputs": [{"Element": {"RowName": "I1"}}]})])
def test_other_sources(tmp_path, table, row):
    foods = [("Jerky", dish()), ("Fruit", dish(source=False))]
    assert names(build(tmp_path, foods, lambda tables: tables[table].append({"Name": "New", **row}))) == ["Fruit", "Jerky"]


def test_piece_of_a_whole_cake_has_a_source(tmp_path):
    def change(tables):
        tables["Items/D_ItemsStatic"][1]["Name"] = "I0_Piece"
        tables["Items/D_ItemTemplate"][1]["ItemStaticData"]["RowName"] = "I0_Piece"
    assert names(build(tmp_path, [("Cake", dish(tags=["Item.Deployable.Food"])), ("Cake Piece", dish(source=False))], change)) == ["Cake Piece"]


def add_drink(tables, effects=None, duration=300, effectiveness=100, crafted=True, name="Contains Green Tea", modifier="M1", **recipe):
    """Let a recipe put effects into a water container: by default the effect of the second food."""
    effects = effects or {"Green_Tea": None}
    for number, (alteration, values) in enumerate(effects.items()):
        tables["Alterations/D_Alterations"].append({"Name": alteration, "DisplayName": localized(name if number == 0 else "Contains Something")})
        tables["Alterations/D_AlterationModifiers"].append(
            {"Name": alteration + "_Row", "Alteration": {"Value": alteration}, "Modifier": {"RowName": modifier if values is None else "Mod" + alteration},
             "ModifierDuration": duration, "ModifierEffectiveness": effectiveness})
        if values is not None:
            tables["Modifiers/D_ModifierStates"].append({"Name": "Mod" + alteration, "GrantedStats": stats(values)})
    if crafted:
        tables["Crafting/D_ProcessorRecipes"].append({"Name": "Tea_Recipe", "Container": {"Value": "Water"}, "Outputs": [
            {"Element": {"RowName": "Container"}, "Alterations": [{"RowName": alteration.lower()} for alteration in effects]}], **recipe})


@pytest.mark.parametrize("source", [True, False])
def test_crafted_drink_shows_what_the_recipe_gives(tmp_path, source):
    tea = dish({"BaseWaterRecovery_+": 300}, {"BaseMaximumStamina_+": 10}, lifetime=900, spoils=0, tags=["FieldGuide.BlackList"], source=source)
    rows = build(tmp_path, [("Jerky", dish()), ("Hot Tea", tea)], add_drink)["rows"]
    # The container decides how much water it restores.
    assert rows[0] == ["Hot Tea", [], "+10", "300s", "", "+10", "+0%", "+0", "+0%", "+0%", []]


def drinks(folder, change):
    return [row for row in build(folder, [("Jerky", dish())], change)["rows"] if row[0] != "Jerky"]


def test_drink_without_an_item_is_named_after_its_effect(tmp_path):
    rows = drinks(tmp_path, lambda tables: add_drink(tables, {"Smoothie": {"BaseExperience_+%": 10, "BaseMeleeDamage_+%": 5}}, name="Contains Fruit Smoothie"))
    assert rows == [["Fruit Smoothie", [], "+0", "300s", "", "+0", "+0%", "+0", "+0%", "+10%", ["+5% Melee Damage"]]]


def test_drink_with_several_effects_adds_them_up(tmp_path):
    effects = {"Treated": {"BaseMeleeDamage_+%": 5}, "Cooling": {"BaseInternalTemperatureModification_+": -500, "BaseMeleeDamage_+%": 5}}
    assert drinks(tmp_path, lambda tables: add_drink(tables, effects, name="Contains Treated Water"))[0][0] == "Treated Water"
    assert drinks(tmp_path, lambda tables: add_drink(tables, effects, name="Contains Treated Water"))[0][-1] == ["+10% Melee Damage", "-5C to Temperature"]


def test_first_effect_may_be_empty(tmp_path):
    rows = drinks(tmp_path, lambda tables: add_drink(tables, {"Filtered": {}, "Cooling": {"BaseMeleeDamage_+%": 5}}, name="Contains Filtered Water"))
    assert (rows[0][0], rows[0][-1]) == ("Filtered Water", ["+5% Melee Damage"])


@pytest.mark.parametrize("left_out", [
    {"Container": {"Value": "None"}}, {"bForceDisableRecipe": True}, {"Metadata": {"RequiredFeatureLevel": {"RowName": "Development"}}}, {"effects": {"Plain": {}}}])
def test_recipes_that_are_no_drink(tmp_path, left_out):
    assert drinks(tmp_path, lambda tables: add_drink(tables, **{"effects": {"Smoothie": {"BaseMeleeDamage_+%": 5}}, **left_out})) == []


def test_two_recipes_for_the_same_drink_give_one_row(tmp_path):
    def change(tables):
        add_drink(tables, {"Smoothie": {"BaseMeleeDamage_+%": 5}})
        tables["Crafting/D_ProcessorRecipes"].append({**tables["Crafting/D_ProcessorRecipes"][-1], "Name": "Other"})
    assert len(drinks(tmp_path, change)) == 1


def test_different_drinks_with_one_name_stop(tmp_path):
    def change(tables):
        add_drink(tables, {"A": {"BaseMeleeDamage_+%": 5}})
        add_drink(tables, {"B": {"BaseMeleeDamage_+%": 10}})
        tables["Crafting/D_ProcessorRecipes"][-1]["Name"] = "Other"
    with pytest.raises(ValueError, match="called Green Tea"):
        drinks(tmp_path, change)


@pytest.mark.parametrize("name", ["", "Has Green Tea", "Contains "])
def test_drink_without_a_usable_name_stops(tmp_path, name):
    with pytest.raises(ValueError, match="Smoothie"):
        drinks(tmp_path, lambda tables: add_drink(tables, {"Smoothie": {"BaseMeleeDamage_+%": 5}}, name=name))


def test_drink_with_an_unknown_effect_stops(tmp_path):
    def change(tables):
        add_drink(tables, {"Smoothie": {"BaseMeleeDamage_+%": 5}})
        tables["Alterations/D_AlterationModifiers"].pop()
    with pytest.raises(ValueError, match="smoothie"):
        drinks(tmp_path, change)


def test_drink_that_nothing_gives_is_left_out(tmp_path):
    foods = [("Jerky", dish()), ("Hot Tea", dish({"BaseWaterRecovery_+": 300}, source=False))]
    assert names(build(tmp_path, foods, lambda tables: add_drink(tables, crafted=False))) == ["Jerky"]


def test_food_hidden_from_the_field_guide_is_listed_if_players_get_it(tmp_path):
    assert names(build(tmp_path, [("Jerky", dish(tags=["FieldGuide.BlackList"]))])) == ["Jerky"]


def test_effect_of_a_recipe_is_not_an_item(tmp_path):
    def change(tables):
        tables["Crafting/D_ProcessorRecipes"][0]["Outputs"][0]["Alterations"] = [{"RowName": "I1"}]
    assert names(build(tmp_path, [("Jerky", dish()), ("Honey Tea", dish(source=False))], change)) == ["Jerky"]


@pytest.mark.parametrize("wrong", [{"duration": 0}, {"duration": "300"}, {"effectiveness": 50}])
def test_unusual_drink_stops(tmp_path, wrong):
    with pytest.raises(ValueError, match="Green_Tea"):
        build(tmp_path, [("Jerky", dish()), ("Hot Tea", dish(source=False))], lambda tables: add_drink(tables, **wrong))


def test_effect_whose_text_has_no_number(tmp_path):
    assert build(tmp_path, [("Soup", dish(effects={**SLOT, "Aura_?": 1}))])["rows"][0][-1] == ["+ Calms Animals"]


def test_sorted_by_name(tmp_path):
    assert names(build(tmp_path, [("Zucchini", dish()), ("apple", dish()), ("Bread", dish())])) == ["apple", "Bread", "Zucchini"]


@pytest.mark.parametrize("left_out", [
    dish(tags=["Item.AnimalFeed"]), dish(tags=["Item.Deployable.Food"]), dish(effects={}), dish({}, {"BaseMeleeDamage_+%": 5}),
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
    ("Traits/D_Decayable", "SpoilTime"), ("Stats/D_Stats", "PositiveDescription"), ("Stats/D_Stats", "DisplayOperations"), ("Items/D_ItemsStatic", "Metadata"),
    ("Items/D_ItemTemplate", "ItemStaticData"), ("Crafting/D_ProcessorRecipes", "Outputs"), ("Items/D_ItemRewards", "Rewards"), ("MetaWorkshop/D_WorkshopItems", "Item"),
    ("Quests/D_DynamicQuestRewardItems", "Rewards"), ("Traits/D_Decayable", "SpoiledItem"), ("Development/D_FeatureLevels", "bEnableForShip"),
    ("Alterations/D_AlterationModifiers", "Alteration"), ("Alterations/D_AlterationModifiers", "Modifier"),
    ("Crafting/D_ProcessorRecipes", "Container")])
def test_renamed_column_stops(tmp_path, table, column):
    def rename(tables):
        for row in tables[table]:
            row["Renamed"] = row.pop(column)
    with pytest.raises(ValueError, match=column):
        build(tmp_path, [("Jerky", dish(level="Laika"))], rename)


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
