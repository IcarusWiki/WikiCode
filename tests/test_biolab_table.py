"""Run with: python -m pytest tests"""

import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "tables")]

import biolab
import generate_tables
from game_data import GameFiles

GAME_FILES = ROOT.parent / "Data" / "InGameFiles"


def name(text):
    return f'NSLOCTEXT("D", "a", "{text}")'


def stats(**values):
    return {f'(Value="{key}")': value for key, value in values.items()}


def point(x, y):
    return {"X": x, "Y": y}


TABLES = {
    "LivingItems/D_LivingItemShopItems.json": [
        {"Name": "Club", "ItemTemplate": {"RowName": "Club"}, "ItemImage": "/Game/UI/T_Club.T_Club", "ItemBackground": "/Game/UI/T_Screen.T_Screen",
         "ShopBackground": "/Game/UI/T_Shop.T_Shop", "Cost": [{"Meta": {"RowName": "Licence"}, "Amount": 1}],
         "RequiredPackageToPurchase": {"RowName": "None"}, "Metadata": {"RequiredFeatureLevel": {"RowName": "GreatHunts"}}},
    ],
    "Items/D_ItemTemplate.json": [{"Name": "Club", "ItemStaticData": {"RowName": "Club"}}],
    "Items/D_ItemsStatic.json": [
        {"Name": "Club", "Itemable": {"RowName": "Club"}, "Durable": {"RowName": "Club"}, "ToolDamage": {"RowName": "Club"},
         "FirearmData": {"RowName": "Club"}, "LivingItem": {"RowName": "Club"}, "AdditionalStats": stats(**{"Slam_?": 1, "Hidden_?": 1})},
    ],
    "Traits/D_Itemable.json": [{"Name": "Club", "DisplayName": name("Big Club"), "Description": name("Hits."), "FlavorText": name("Ouch. "), "Weight": 12000}],
    "Traits/D_Durable.json": [{"Name": "Club", "Max_Durability": 25000}],
    "Tools/D_ToolDamage.json": [{"Name": "Club", "Melee_Damage": 130, "Felling_Damage": 0}],
    "Tools/D_FirearmData.json": [
        {"Name": "Club", "AmmoCapacity": 6, "RoundsPerMinute": 80, "ReloadTime": 3.75, "LaunchForce": 600, "DamageMultiplier": 1.5},
    ],
    "Traits/D_LivingItem.json": [
        {"Name": "Club", "UpgradeSlots": [
            {"SlotPosition2D": point(500, -400), "PinBendPosition2D": point(500, 100), "PinPosition2D": point(-100, 100),
             "AvailableUpgrades": [{"RowName": "Plate"}, {"RowName": "Core"}]},
        ]},
    ],
    "LivingItems/D_LivingItemUpgrades.json": [
        {"Name": "Plate", "AlterationToApply": {"RowName": "Plate"}, "UpgradeCost": [{"Meta": {"RowName": "Biomass"}, "Amount": 20}]},
        {"Name": "Core", "AlterationToApply": {"RowName": "Core"}, "UpgradeCost": [{"Meta": {"RowName": "Biomass"}, "Amount": 30}]},
    ],
    "Alterations/D_Alterations.json": [
        {"Name": "Plate", "DisplayName": name("Weighted Plates"), "Description": name("Heavy."), "Icon": "/Game/UI/T_P1.T_P1",
         "Stats": stats(**{"BaseMeleeDamage_+": 50, "BaseFirearmLoudness_+%": -90, "Hidden_?": 1})},
        {"Name": "Core", "DisplayName": name("Core"), "Description": name(""), "Icon": "/Game/UI/T_P2.T_P2", "Stats": stats(**{"Radius_+": 300})},
    ],
    "Stats/D_Stats.json": [
        {"Name": "BaseMeleeDamage_+", "PositiveDescription": name("+{0} Melee Damage"), "NegativeDescription": name("-{0} Melee Damage")},
        {"Name": "BaseFirearmLoudness_+%", "PositiveDescription": name("+{0}% Loudness "), "NegativeDescription": name("-{0}% Loudness ")},
        {"Name": "Radius_+", "PositiveDescription": name("{0}m Radius"), "NegativeDescription": "", "DisplayOperations": [{"Operation": "Division", "Value": 100}]},
        {"Name": "BaseProjectileDamage_+%", "PositiveDescription": name("+{0}% Projectile Damage"), "NegativeDescription": name("-{0}% Projectile Damage")},
        {"Name": "Slam_?", "PositiveDescription": name("Heavy Slam"), "NegativeDescription": ""},
        {"Name": "Hidden_?", "PositiveDescription": "", "NegativeDescription": "", "bHideStatInUserInterface": True},
    ],
    "Currency/D_MetaCurrency.json": [
        {"Name": "Credits", "DisplayName": name("Ren"), "Icon": "/Game/UI/Ren.Ren", "Color": {"R": 248, "G": 201, "B": 68, "A": 255}},
        {"Name": "Biomass", "DisplayName": name("Legendary Biomass"), "Icon": "/Game/UI/Bio.Bio", "Color": {"B": 101, "G": 165, "A": 255}},
        {"Name": "Licence", "DisplayName": name("Legendary Licence"), "Icon": "/Game/UI/Lic.Lic", "Color": {"B": 255, "G": 243, "A": 255}},
    ],
    "Currency/D_CurrencyConversions.json": [
        {"Name": "Licence", "StartingCurrency": {"RowName": "Credits"}, "StartingAmount": 15000, "ConvertedCurrency": {"RowName": "Licence"}, "ConvertedAmount": 1},
    ],
}


@pytest.fixture
def tables():
    return copy.deepcopy(TABLES)


def game(folder, tables):
    for path, rows in tables.items():
        file = folder / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps({"Rows": rows}), encoding="utf-8")
    return GameFiles(folder)


def test_weapon(tmp_path, tables):
    data = biolab.build(game(tmp_path, tables), {})
    club = data["weapons"][0]
    assert club["name"] == "Big Club" and club["description"] == "Hits." and club["flavor"] == "Ouch."
    assert (club["picture"], club["background"], club["shop_background"]) == ("T_Club", "T_Screen", "T_Shop")
    assert club["cost"] == [["Licence", 1]]
    assert data["licence"] == {"amount": 15000, "currency": "Credits", "received": 1, "received_currency": "Licence"}
    assert data["currencies"]["Biomass"] == {"name": "Legendary Biomass", "icon": "Bio", "color": "#00a565"}


def test_calculated_stats(tmp_path, tables):
    rows = {row["label"]: row for row in biolab.build(game(tmp_path, tables), {})["weapons"][0]["stats"]}
    assert rows["Health"] == {"label": "Health", "kind": "number", "base": 25000}
    assert rows["Melee Damage"] == {"label": "Melee Damage", "kind": "number", "base": 130, "flat": "BaseMeleeDamage_+", "percent": "BaseMeleeDamage_+%"}
    assert rows["Reload Speed"] == {"label": "Reload Speed", "kind": "seconds", "base": 3.75, "divide": "BaseReloadSpeed_+%"}
    assert rows["Rate of Fire"]["base"] == 80 and rows["Ammo Capacity"]["base"] == 6 and rows["Launch Force"]["base"] == 600
    assert rows["Item Weight"] == {"label": "Item Weight", "kind": "weight", "base": 12000, "flat": "BaseWeight_+"}
    assert rows["Felling Damage"]["base"] == 0  # the script shows it only once an upgrade adds some


def test_effects_have_the_games_wording_and_leave_out_internal_ones(tmp_path, tables):
    data = biolab.build(game(tmp_path, tables), {})
    club = data["weapons"][0]
    plates = club["slots"][0]["upgrades"][0]
    assert plates["effects"] == [["BaseMeleeDamage_+", 50], ["BaseFirearmLoudness_+%", -90]]
    assert data["effects"]["BaseFirearmLoudness_+%"] == {"plus": "+{0}% Loudness", "minus": "-{0}% Loudness"}
    assert data["effects"]["Radius_+"] == {"plus": "{0}m Radius", "minus": "", "factor": 0.01}
    assert "Hidden_?" not in data["effects"]
    # The weapon's own damage bonus comes from another field and must not be added to those of the upgrades
    assert club["effects"] == [["WeaponDamage", 50], ["Slam_?", 1]]
    assert data["effects"]["WeaponDamage"] == data["effects"].get("BaseProjectileDamage_+%", {"plus": "+{0}% Projectile Damage", "minus": "-{0}% Projectile Damage"})


def test_slot_positions_and_corrected_points(tmp_path, tables):
    slot = biolab.build(game(tmp_path, tables), {})["weapons"][0]["slots"][0]
    assert (slot["at"], slot["bend"], slot["pin"]) == ([500, -400], [500, 100], [-100, 100])
    slot = biolab.build(game(tmp_path, tables), {"Club": {"pins": [[0, 50]]}})["weapons"][0]["slots"][0]
    assert (slot["bend"], slot["pin"]) == ([500, 50], [0, 50])


def test_corrected_points_must_fit_the_slots(tmp_path, tables):
    with pytest.raises(ValueError, match="Club"):
        biolab.build(game(tmp_path, tables), {"Club": {"pins": [[0, 50], [1, 1]]}})
    for point_ in (["left", 5], [5], [5, False]):
        with pytest.raises(ValueError, match="Club"):
            biolab.build(game(tmp_path, tables), {"Club": {"pins": [point_]}})


def test_rows_put_dlc_weapons_first_and_split_by_expansion(tmp_path, tables):
    shop = tables["LivingItems/D_LivingItemShopItems.json"]
    first = shop[0]
    shop[:] = [
        {**first, "Name": "Old"}, {**first, "Name": "Dlc", "RequiredPackageToPurchase": {"RowName": "Great_Hunts"}},
        {**first, "Name": "New", "Metadata": {"RequiredFeatureLevel": {"RowName": "DangerousHorizons"}}}, {**first, "Name": "Old2"},
    ]
    data = biolab.build(game(tmp_path, tables), {})
    assert [[data["weapons"][index - 1]["id"] for index in row] for row in data["store"]] == [["Dlc"], ["Old", "Old2"], ["New"]]


def no_slots(t): t["Traits/D_LivingItem.json"][0]["UpgradeSlots"] = []
def no_upgrades(t): t["Traits/D_LivingItem.json"][0]["UpgradeSlots"][0]["AvailableUpgrades"] = []
def unknown_upgrade(t): t["LivingItems/D_LivingItemUpgrades.json"][0]["Name"] = "Other"
def no_name(t): t["Alterations/D_Alterations.json"][0]["DisplayName"] = ""
def no_cost(t): t["LivingItems/D_LivingItemUpgrades.json"][0]["UpgradeCost"] = []
def unknown_currency(t): t["LivingItems/D_LivingItemUpgrades.json"][0]["UpgradeCost"][0]["Meta"]["RowName"] = "Gold"
def unknown_operation(t): t["Stats/D_Stats.json"][2]["DisplayOperations"] = [{"Operation": "Modulo", "Value": 2}]
def unknown_effect(t): t["Stats/D_Stats.json"].pop(0)
def diagonal(t): t["Traits/D_LivingItem.json"][0]["UpgradeSlots"][0]["PinBendPosition2D"] = point(1, 2)
def no_licence_price(t): t["Currency/D_CurrencyConversions.json"].clear()
def no_shop(t): t["LivingItems/D_LivingItemShopItems.json"].clear()
def dangling_trait(t): t["Items/D_ItemsStatic.json"][0]["FirearmData"]["RowName"] = "Renamed"
def text_amount(t): t["LivingItems/D_LivingItemUpgrades.json"][0]["UpgradeCost"][0]["Amount"] = "20"
def infinite_effect(t): t["Alterations/D_Alterations.json"][0]["Stats"]['(Value="BaseMeleeDamage_+")'] = float("inf")
def text_stat(t): t["Tools/D_ToolDamage.json"][0]["Melee_Damage"] = "130"
def bad_color(t): t["Currency/D_MetaCurrency.json"][1]["Color"]["G"] = 1000
def bad_position(t): t["Traits/D_LivingItem.json"][0]["UpgradeSlots"][0]["SlotPosition2D"]["X"] = "500"
def zero_divisor(t): t["Stats/D_Stats.json"][2]["DisplayOperations"][0]["Value"] = 0
def text_factor(t): t["Stats/D_Stats.json"][2]["DisplayOperations"][0]["Value"] = "2"
def endless_factor(t): t["Stats/D_Stats.json"][2]["DisplayOperations"][0]["Value"] = float("inf")
def huge_cost(t): t["LivingItems/D_LivingItemUpgrades.json"][0]["UpgradeCost"][0]["Amount"] = 1e9 + 1
def bad_picture(t): t["Alterations/D_Alterations.json"][0]["Icon"] = "/Game/UI/A.A|link=evil]]"


@pytest.mark.parametrize("change, message", [
    (no_slots, "slots"), (no_upgrades, "upgrades"), (unknown_upgrade, "Plate"), (no_name, "name"), (no_cost, "cost"), (unknown_currency, "Gold"),
    (unknown_operation, "Modulo"), (unknown_effect, "BaseMeleeDamage_"), (diagonal, "Club"), (no_licence_price, "[Ll]icence"), (no_shop, "weapons"),
    (bad_picture, "picture"), (dangling_trait, "Renamed"), (text_amount, "Amount"), (infinite_effect, "BaseMeleeDamage_"), (text_stat, "Melee_Damage"),
    (bad_color, "color"), (bad_position, "Club"), (zero_divisor, "Radius_"), (text_factor, "Radius_"), (endless_factor, "Radius_"), (huge_cost, "Amount"),
])
def test_stops_on_data_it_does_not_understand(tmp_path, tables, change, message):
    change(tables)
    with pytest.raises(ValueError, match=message):
        biolab.build(game(tmp_path, tables), {})


def test_licence_is_known_even_if_no_weapon_costs_one(tmp_path, tables):
    tables["LivingItems/D_LivingItemShopItems.json"][0]["Cost"][0]["Meta"]["RowName"] = "Biomass"
    tables["Currency/D_CurrencyConversions.json"][0]["ConvertedAmount"] = 5
    data = biolab.build(game(tmp_path, tables), {})
    assert "Licence" in data["currencies"] and data["licence"]["received"] == 5


def test_the_size_check_notices_lost_weapons(tmp_path, tables):
    shop = tables["LivingItems/D_LivingItemShopItems.json"]
    first = shop[0]
    one = biolab.lua(game(tmp_path, tables))
    shop[:] = [{**first, "Name": f"Club{number}"} for number in range(9)]
    many = biolab.lua(game(tmp_path, tables))
    assert generate_tables.size(one)[0] * 2 < generate_tables.size(many)[0]


def test_lua(tmp_path, tables):
    text = biolab.lua(game(tmp_path, tables))
    assert text.startswith("-- Auto-generated from game data by tables/biolab.py\n-- Do not edit") and '["name"] = "Big Club"' in text


@pytest.mark.skipif(not GAME_FILES.is_dir(), reason="needs IcarusWiki/Data next to this repo")
def test_real_game_files():
    data = biolab.build(GameFiles(GAME_FILES), biolab.read_pictures())
    weapons = {weapon["name"]: weapon for weapon in data["weapons"]}
    assert [[data["weapons"][index - 1]["name"] for index in row] for row in data["store"]][0] == ["Anti-materiel Rifle", "Tactical Bow", "Mining Armature"]
    assert len(weapons) >= 9 and all(weapon["slots"] for weapon in weapons.values())
    assert weapons["Frontier Revolver"]["effects"] == [["WeaponDamage", 50], ["BaseCriticalDamage_+%", 25]]
    assert data["effects"]["BaseHardenedPointPenetration_%"]["max"] == 100
    assert set(biolab.read_pictures()) <= {weapon["id"] for weapon in data["weapons"]}
