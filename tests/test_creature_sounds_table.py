"""Run with: python -m pytest tests"""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "tables")]

import creature_sounds
from game_data import GameFiles

GAME_FILES = ROOT.parent / "Data" / "InGameFiles"


def build(folder, *creatures):
    """creatures: pairs of display name and sound"""
    rows = []
    for number, (name, sound) in enumerate(creatures):
        row = {"Name": f"C{number}", "CreatureName": f'NSLOCTEXT("T", "K", "{name}")'}
        if sound:
            row["CreatureSound"] = f"/Game/FMOD/Events/UI/Bestiary/CREATURES/{sound}.{sound}"
        rows.append(row)
    (folder / "Bestiary").mkdir()
    table = {"Defaults": {"CreatureName": "", "CreatureSound": "None"}, "Rows": rows}
    (folder / "Bestiary" / "D_BestiaryData.json").write_text(json.dumps(table), encoding="utf-8")
    return creature_sounds.build(GameFiles(folder))


def test_creatures_can_share_a_sound_and_are_sorted(tmp_path):
    assert list(build(tmp_path, ("Wolf", "S_WOLF"), ("Boar", "S_BOAR"), ("Pig", "S_BOAR")).items()) == [
        ("Boar", "S_BOAR.ogg"), ("Pig", "S_BOAR.ogg"), ("Wolf", "S_WOLF.ogg")]


def test_creature_without_a_sound_and_unreleased_ones_are_left_out(tmp_path):
    assert build(tmp_path, ("Wolf", "S_WOLF"), ("Fox", None), ("[DNT] Dragon", "S_DRAGON")) == {"Wolf": "S_WOLF.ogg"}


def test_articles_with_another_name_than_in_the_bestiary(tmp_path):
    creatures = ("Mammoth", "S_M"), ("Lava Broodlings", "S_L"), ("Hammerhead", "S_H")
    assert list(build(tmp_path, *creatures)) == ["Hammerhead Slug", "Lava Broodling", "Woolly Mammoth"]


def test_two_sounds_for_one_article_are_an_error(tmp_path):
    with pytest.raises(ValueError, match="Wolf"):
        build(tmp_path, ("Wolf", "S_A"), ("Wolf", "S_B"))


def test_creature_without_a_name_is_an_error(tmp_path):
    with pytest.raises(ValueError, match="C0"):
        build(tmp_path, ("", "S_A"))


def test_unknown_sound_format_is_an_error(tmp_path):
    (tmp_path / "Bestiary").mkdir()
    row = {"Name": "C0", "CreatureName": 'NSLOCTEXT("T", "K", "Wolf")', "CreatureSound": "something else"}
    (tmp_path / "Bestiary" / "D_BestiaryData.json").write_text(json.dumps({"Rows": [row]}), encoding="utf-8")
    with pytest.raises(ValueError, match="C0"):
        creature_sounds.build(GameFiles(tmp_path))


def test_no_sounds_at_all_is_an_error(tmp_path):
    with pytest.raises(ValueError, match="no creature"):
        build(tmp_path, ("Fox", None))


def test_files_are_named_after_the_sound_event():
    # AssetSync must use the same names. It is another repo, so this test can't notice a change there.
    bestiary = json.loads((GAME_FILES / "Bestiary" / "D_BestiaryData.json").read_text(encoding="utf-8-sig"))["Rows"]
    events = {row["CreatureSound"].rsplit("/", 1)[1].split(".")[0] for row in bestiary if row.get("CreatureSound", "None") != "None"}
    files = set(creature_sounds.build(GameFiles(GAME_FILES)).values())
    assert files and files <= {f"{event}.ogg" for event in events}


def test_real_game_files():
    sounds = creature_sounds.build(GameFiles(GAME_FILES))
    assert sounds["Wolf"] == "UI_BESTIARY_CRE_WOLF.ogg" and len(sounds) > 90
    lua = creature_sounds.lua(GameFiles(GAME_FILES))
    assert '    ["Wolf"] = "UI_BESTIARY_CRE_WOLF.ogg",\n' in lua
    assert len(re.findall(r'^    \["', lua, re.M)) == len(sounds)


def hidden(css):
    """The selectors of the rules that only hide something."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    return {" ".join(selector.split()) for selector in re.findall(r"([^{}]+)\{\s*display:\s*none;?\s*\}", css)}


def test_button_is_hidden_when_it_cannot_play_and_in_print():
    screen, printed = (ROOT / "css" / "creature-sound.css").read_text(encoding="utf-8").split("@media print {")
    assert ".iww-creature-sound a.ext-audiobutton[data-state='error']" in hidden(screen)
    assert ".iww-creature-sound" in hidden(printed)
