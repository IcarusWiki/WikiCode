"""Tests for the mission tree data. Needs IcarusWiki/Data cloned next to this repo."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
GAME_DATA = REPO.parent / "Data" / "InGameFiles"
DATA_DIRS = ["Talents", "Traits", "Items", "MetaWorkshop", "Stats", "Prospects",
             "Factions", "Currency", "Flags", "DLC"]
OTHER_FILES = ["TalentData.lua", "TechData.lua", "AnimalTalentData.lua", "WorkshopData.lua"]
MAPS = ["Prospect_Olympus", "Prospect_Styx", "Prospect_Prometheus", "Prospect_Elysium"]

pytestmark = pytest.mark.skipif(not GAME_DATA.is_dir(), reason="IcarusWiki/Data is not cloned")


def generate(in_dir, out_dir):
    return subprocess.run(
        [sys.executable, str(REPO / "scripts" / "generate_tree_data.py"),
         "--in-dir", str(in_dir), "--out-dir", str(out_dir)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )


def rows(folder, name):
    data = json.loads((GAME_DATA / folder / name).read_text(encoding="utf-8"))
    return data["Rows"]


def block(lua, name):
    """Return the text of one top-level entry of a generated table."""
    match = re.search(r'^    \["' + re.escape(name) + r'"\] = \{\n(.*?)^    \},', lua, re.M | re.S)
    assert match, f"{name} is not in the output"
    return match.group(1)


def nodes(lua):
    section = lua.split("data.nodes = {")[1].split("data.connections = {")[0]
    names = re.findall(r'^    \["([^"]+)"\] = \{', section, re.M)
    return {name: block(section, name) for name in names}


@pytest.fixture(scope="module")
def lua(tmp_path_factory):
    out = tmp_path_factory.mktemp("generated")
    result = generate(GAME_DATA, out)
    assert result.returncode == 0, result.stdout + result.stderr
    return (out / "MissionData.lua").read_text(encoding="utf-8")


def expected_missions():
    known = {row["Name"] for row in rows("Prospects", "D_ProspectList.json")}
    return [
        row for row in rows("Talents", "D_Talents.json")
        if row.get("TalentTree", {}).get("RowName") in MAPS
        and row.get("TalentType") != "Reroute"
        and row["ExtraData"]["RowName"] in known
    ]


@pytest.mark.parametrize("tree", MAPS)
def test_counter_shows_only_the_number_of_real_missions(lua, tree):
    total = sum(row["TalentTree"]["RowName"] == tree for row in expected_missions())
    region = block(lua, tree)
    assert f"mission_count = {total}," in region
    assert f'mission_count_label = "{total}",' in region


def test_mission_without_game_data_is_left_out(lua):
    assert "Prospect_OLY_Riverlands_Extraction" not in lua


@pytest.mark.parametrize("tree,background", list(zip(MAPS, [
    "T_Communicator_M_OLY", "T_Communicator_M_STYX", "T_Communicator_M_PRO", "T_Communicator_M_ELY"])))
def test_each_map_has_its_tree_background(lua, tree, background):
    assert f'tree_background = "{background}",' in block(lua, tree)


def test_short_missions_are_the_ones_of_a_day_or_less(lua):
    for name, text in nodes(lua).items():
        if "reroute = true" in text:
            continue
        days, hours, mins = (
            int(re.search(rf"duration_{part} = (\d+),", text).group(1))
            for part in ("days", "hours", "mins"))
        is_short = days * 1440 + hours * 60 + mins <= 1440
        assert f"short_duration = {str(is_short).lower()}," in text, name


def test_full_days_are_shown_as_days(lua):
    # The game shows Highrise's 24 hours as 01 00 00
    assert 'duration = "01 00 00",' in nodes(lua)["Prospect_Styx_A_Construction"]
    assert all(int(hours) < 24 for hours in re.findall(r"duration_hours = (\d+),", lua))


def test_missions_that_need_a_dlc_say_which(lua):
    packages = {row["Name"] for row in rows("DLC", "D_DLCPackageData.json")}
    expected = {
        row["Name"] for row in expected_missions()
        if any(flag["RowName"] in packages for flag in row.get("RequiredFlags", [])
               if flag["DataTableName"] == "D_DLCPackageData")
    }
    all_nodes = nodes(lua)
    assert {name for name, text in all_nodes.items() if "dlc = {" in text} == expected
    text = all_nodes["Prospect_Styx_A_Research"]
    assert 'label = "Matariki Mission",' in text
    assert 'icon = "T_ICON_Money_Symbol_Double",' in text


def test_link_avoids_the_disambiguation_page(lua):
    assert 'page_name = "Null Sector (Mission)",' in nodes(lua)["Prospect_Pro_Nullsector_Story"]


def test_every_unlock_text_is_included(lua):
    by_name = {row["Name"]: row for row in rows("Factions", "D_FactionMissions.json")}
    prospects = {row["Name"]: row for row in rows("Prospects", "D_ProspectList.json")}
    expected = {
        row["Name"] for row in expected_missions()
        if by_name.get(prospects[row["ExtraData"]["RowName"]].get("FactionMission", {}).get("RowName"), {})
        .get("CharacterFlagsRewarded")
    }
    actual = {name for name, text in nodes(lua).items() if re.search(r'effect = "[^"]', text)}
    assert actual == expected


def test_blueprint_rewards_have_name_and_icon(lua):
    text = nodes(lua)["Prospect_ELY_Story_1"]
    assert text.count('kind = "workshop"') == 3
    all_unlocks = re.findall(r'label = "([^"]*)",\n\s+icon = "([^"]*)",\n\s+kind = "blueprint"', lua)
    assert all_unlocks and all(label and icon for label, icon in all_unlocks)


def test_talent_point_rewards_say_how_many(lua):
    text = nodes(lua)["Prospect_Pro_Nullsector_Story"]
    assert 'label = "+3 talent points"' in text
    assert 'kind = "talent"' in text


def test_picture_prefers_the_one_set_on_the_tree(lua):
    assert 'image = "T_Prospect_PROSTORY_4_Large",' in nodes(lua)["Prospect_ELY_SQ_Igloo"]


def test_picture_falls_back_to_the_mission_picture(lua):
    prospects = {row["Name"]: row for row in rows("Prospects", "D_ProspectList.json")}
    row = next(r for r in expected_missions() if r.get("Icon", "None") == "None")
    picture = prospects[row["ExtraData"]["RowName"]]["ProspectImage"].rstrip("'").split(".")[-1]
    assert f'image = "{picture}",' in nodes(lua)[row["Name"]]


# ── Broken game data ─────────────────────────────────────────────────────

def edit(data_dir, folder, name, change):
    path = data_dir / folder / name
    data = json.loads(path.read_text(encoding="utf-8"))
    change(data["Rows"])
    path.write_text(json.dumps(data), encoding="utf-8")


def remove_picture(data_dir):
    edit(data_dir, "Prospects", "D_ProspectList.json",
         lambda all_rows: next(r for r in all_rows if r["Name"] == "STYX_B_Research").pop("ProspectImage"))
    return "STYX_B_Research"


def break_reward(data_dir):
    def change(all_rows):
        row = next(r for r in all_rows if r["Name"] == "GrantedWorkshop_ELY_Seeds")
        row["WorkshopUnlocks"][0]["RowName"] = "Meta_Not_Real"
    edit(data_dir, "Flags", "D_AccountFlags.json", change)
    return "Meta_Not_Real"


def add_unknown_map(data_dir):
    def change(all_rows):
        next(r for r in all_rows if r["Name"] == "Prospect_Styx")["DisplayName"] = \
            'NSLOCTEXT("D_TalentArchetypes", "X", "Atlantis")'
    edit(data_dir, "Talents", "D_TalentArchetypes.json", change)
    return "atlantis"


@pytest.mark.parametrize("break_data", [remove_picture, break_reward, add_unknown_map])
def test_broken_mission_keeps_last_good_file_and_updates_the_rest(tmp_path, break_data):
    data_dir, out = tmp_path / "in", tmp_path / "out"
    for folder in DATA_DIRS:
        shutil.copytree(GAME_DATA / folder, data_dir / folder)
    out.mkdir()
    (out / "MissionData.lua").write_text("last good", encoding="utf-8")
    culprit = break_data(data_dir)

    result = generate(data_dir, out)

    assert result.returncode == 3, result.stdout[-2000:] + result.stderr[-2000:]
    assert culprit in result.stdout + result.stderr
    assert (out / "MissionData.lua").read_text(encoding="utf-8") == "last good"
    assert all((out / name).stat().st_size > 1000 for name in OTHER_FILES)
