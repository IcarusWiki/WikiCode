"""Tests for the blueprint, workshop and talent tree data. Needs IcarusWiki/Data cloned next to this repo."""
import re

import pytest

from helpers import GAME_DATA, block, generate, nodes, rows

pytestmark = pytest.mark.skipif(not GAME_DATA.is_dir(), reason="IcarusWiki/Data is not cloned")

# Counts read from the game's own blueprint screens
SETS = {"Cloth_Chest_Armor": 5, "Bone_Chest_Armor": 5, "Water_Purifier_T1": 2, "Animal_Baits": 2,
        "Solar_Panel": 4, "Terraforming_Dust": 3}
NOT_SETS = ["Fireplace", "Wood_Spear", "Bandage_Basic", "Suture_Kit", "Epoxy", "Lithium_Knife"]


@pytest.fixture(scope="module")
def generated(tmp_path_factory):
    out = tmp_path_factory.mktemp("generated")
    result = generate(GAME_DATA, out)
    assert result.returncode == 0, result.stdout + result.stderr
    return lambda name: (out / name).read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def tech(generated):
    return generated("TechData.lua")


@pytest.fixture(scope="module")
def workshop(generated):
    return generated("WorkshopData.lua")


@pytest.fixture(scope="module")
def talent(generated):
    return generated("TalentData.lua")


def talents():
    return {row["Name"]: row for row in rows("Talents", "D_Talents.json")}


def strings(text, field):
    match = re.search(rf"^        {field} = \{{ (.*) \}},$", text, re.M)
    return re.findall(r'"((?:[^"\\]|\\.)*)"', match.group(1)) if match else []


def amounts(text, field):
    match = re.search(rf"^        {field} = \{{\n(.*?)^        \}},", text, re.M | re.S)
    return [int(n) for n in re.findall(r"amount = (\d+)", match.group(1))] if match else []


@pytest.mark.parametrize("name,count", SETS.items())
def test_badge_counts_match_the_game(tech, name, count):
    assert f"recipes = {count}," in block(tech, name)


@pytest.mark.parametrize("name", NOT_SETS)
def test_single_items_have_no_badge(tech, name):
    assert "recipes =" not in block(tech, name)


def test_every_set_lists_what_it_unlocks(tech):
    for name, text in nodes(tech).items():
        assert ("recipes =" in text) == bool(strings(text, "unlocks")), name


def test_unlocks_and_benches(tech):
    text = block(tech, "Water_Purifier_T1")
    assert strings(text, "unlocks") == ["Basic Water Purifier", "Basic Rainwater Purifier"]
    assert strings(text, "made_at") == ["Character"]


def test_unlocks_name_each_item_once(tech):
    for name, text in nodes(tech).items():
        unlocks = strings(text, "unlocks")
        assert len(unlocks) == len(set(unlocks)), name
        assert not any("_" in unlock for unlock in unlocks), name


def test_almost_every_blueprint_says_where_it_is_crafted(tech):
    missing = [name for name, text in nodes(tech).items()
               if "reroute = true" not in text and not strings(text, "made_at")]
    assert len(missing) <= 8, missing


def test_item_name_is_on_single_items_only(tech):
    assert 'item = "Stone_Knife",' in block(tech, "Stone_Knife")
    for name, text in nodes(tech).items():
        assert not ("item = " in text and "recipes =" in text), name


def test_symbols(tech):
    dlc = {name for name, row in talents().items()
           if any(flag["DataTableName"] == "D_DLCPackageData" for flag in row.get("RequiredFlags", []))}
    assert {name for name, text in nodes(tech).items() if "dlc = {" in text} == dlc & set(nodes(tech))
    assert "T_FeatureLevel_DH" in block(tech, "Terraforming_Dust")
    assert "expansion =" not in block(tech, "Stone_Knife")


def test_source_names_the_mission(tech):
    prospects = {row["Name"]: row for row in rows("Prospects", "D_ProspectList.json")}
    mission = re.search(r'"([^"]+)"\)$', prospects["STYX_C_Fishing"]["DropName"]).group(1)
    assert f'source = "Mission reward: {mission.title() if mission.isupper() else mission}",'.lower() \
        in block(tech, "Scorpion_FishingRod").lower()
    assert "source =" not in block(tech, "Stone_Knife")


def test_workshop_names_and_costs(workshop):
    dog = block(workshop, "Workshop_Creature_Dog_A1")
    assert 'name = "Cryogenically Frozen Golden Labrador",' in dog
    assert amounts(dog, "research") == [500, 250]
    assert amounts(dog, "craft") == [250]
    assert 'color = "' in dog
    assert not re.search(r'name = "Creature [A-Z]', workshop)


def test_name_plates_fit_on_the_canvas(tech):
    tiers = {name: block(tech, name) for name in re.findall(r'^    \["(Blueprint_[^"]+)"\] = \{', tech, re.M)}
    size = {name: (int(re.search(r"canvas_w = (\d+)", text)[1]), int(re.search(r"canvas_h = (\d+)", text)[1]))
            for name, text in tiers.items()}
    for name, text in nodes(tech).items():
        width, height = size[re.search(r'tree = "([^"]+)"', text)[1]]
        x, y = (int(re.search(rf" {axis} = (\d+)", text)[1]) for axis in "xy")
        assert 50 <= x and x + 92 + 50 <= width and y + 92 + 60 <= height, name


def test_talent_backgrounds(talent):
    assert 'background = "Survival_Resources_Background"' in talent
    assert 'background = "Solo_Background"' in talent
    assert "EmptyAsset" not in talent


def test_fields_the_published_modules_read_are_still_there(tech, workshop, talent):
    for lua, order in ((tech, "tier_order"), (workshop, "category_order"), (talent, "tab_order")):
        assert f"data.{order} = {{" in lua and "data.connections = {" in lua
        for name, text in nodes(lua).items():
            for field in ("name", "icon", "tree", "x", "y"):
                assert f"        {field} = " in text, (name, field)
    for lua in (tech, workshop, talent):
        for field in ("label", "icon", "line_method", "node_size", "canvas_w", "canvas_h"):
            assert f"{field} = " in lua


def test_tiles_have_the_name_of_their_item(tech):
    # The game shows "Character Crafting", although the tile's own name is "Hand Crafting"
    for name, label in (("Player_Crafting", "Character Crafting"), ("Dirt_Corner", "Dirt Corner"),
                        ("Water_Purifier_T1", "Basic Water Purifiers")):
        assert f'name = "{label}",' in block(tech, name)


def test_workshop_categories_have_their_own_icons(workshop):
    assert 'label = "Envirosuits",\n        icon = "Icon_PlayerSlot",' in workshop
    assert 'label = "Norex",\n        icon = "T_Icon_Workshop_Biolab",' in workshop
    assert "ITEM_Meta_Pickaxe" not in workshop.split("data.nodes")[0]


def test_unlocks_are_real_item_names(tech):
    # Recipes and item tables don't always agree on capitals: WildFlower, Wildflower
    real = set()
    for row in rows("Traits", "D_Itemable.json"):
        found = re.search(r'"((?:[^"\\]|\\.)*)"\s*\)$', row.get("DisplayName") or "")
        if found:
            real.add(found[1].strip())
    listed = {name for text in nodes(tech).values() for name in strings(text, "unlocks")}
    assert sorted(name for name in listed if name.strip() not in real) == []
