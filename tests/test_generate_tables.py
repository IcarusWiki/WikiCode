"""Run with: python -m pytest tests"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import generate_tables as generator

GAME_FILES = ROOT.parent / "Data" / "InGameFiles"
GOOD = 'def build(game):\n    return {"columns": [{"label": "A", "type": "text"}], "rows": [["x"]]}\n'


@pytest.fixture
def run(tmp_path):
    """Run the generator with pretend tables. Returns the exit code."""
    def run(scripts, *options):
        folder = tmp_path / "tables"
        folder.mkdir(exist_ok=True)
        for name, code in scripts.items():
            (folder / f"{name}.py").write_text(code, encoding="utf-8")
        entries = {name: {"script": name, "file": f"generated/{name}.lua", "page": f"Module:{name}"} for name in scripts}
        (folder / "tables.json").write_text(json.dumps(entries), encoding="utf-8")
        return generator.main(["--in-dir", str(tmp_path), "--out-dir", str(tmp_path / "out"), "--tables", str(folder / "tables.json"), *options])
    run.file = lambda name: tmp_path / "out" / "generated" / f"{name}.lua"
    return run


def keep_old(run, name, text):
    run.file(name).parent.mkdir(parents=True)
    run.file(name).write_text(text, encoding="utf-8")


def test_writes_a_lua_module(run):
    assert run({"Good": GOOD}) == 0
    assert run.file("Good").read_text(encoding="utf-8") == (
        "-- Auto-generated from game data by tables/Good.py\n"
        "-- Do not edit manually. Re-run the script to update.\n"
        'return {\n    ["columns"] = {\n        { ["label"] = "A", ["type"] = "text" },\n    },\n    ["rows"] = {\n        { "x" },\n    },\n}\n'
    )


@pytest.mark.parametrize("broken, reason", [
    ('def build(game):\n    return game.rows("Gone.json")\n', "Gone.json is missing"),
    ("def build(game):\n    return None + 1\n", "TypeError"),
    ("def build(game:\n", "SyntaxError"),
    ('def build(game):\n    return {"columns": [], "rows": []}\n', "has no rows"),
    (GOOD.replace('[["x"]]', '[["x", "y"]]'), "2 values but the table has 1 columns"),
])
def test_one_broken_table_does_not_stop_the_others(run, capsys, broken, reason):
    keep_old(run, "Broken", "last good version")
    assert run({"Broken": broken, "Good": GOOD}) == 1
    assert run.file("Good").is_file()
    assert run.file("Broken").read_text(encoding="utf-8") == "last good version"
    error = capsys.readouterr().err
    assert "::error::Table Broken was not updated: " in error and reason in error and "Good" not in error


def test_less_than_half_the_size_is_refused(run, capsys):
    keep_old(run, "Good", "x" * 2000)
    assert run({"Good": GOOD}) == 1
    assert run.file("Good").read_text(encoding="utf-8") == "x" * 2000
    assert "less than half" in capsys.readouterr().err


def rows_script(columns, rows):
    return f'def build(game):\n    return {{"columns": [{{"label": "Long column title", "type": "text"}}] * {columns}, "rows": [["x"] * {columns}] * {rows}}}\n'


def test_less_than_half_the_rows_is_refused(run, capsys):
    assert run({"Wide": rows_script(20, 10)}) == 0
    old = run.file("Wide").read_text(encoding="utf-8")
    assert run({"Wide": rows_script(20, 4)}) == 1
    assert run.file("Wide").read_text(encoding="utf-8") == old and "4 instead of 10 rows" in capsys.readouterr().err
    assert run({"Wide": rows_script(20, 5)}) == 0


def test_accept_smaller_allows_it(run):
    keep_old(run, "Good", "x" * 2000)
    assert run({"Good": GOOD}, "--accept-smaller", "Good") == 0
    assert run.file("Good").read_text(encoding="utf-8").startswith("-- Auto-generated")


def test_only_runs_the_named_table(run):
    assert run({"Good": GOOD, "Other": GOOD}, "--only", "Other") == 0
    assert run.file("Other").is_file() and not run.file("Good").exists()


@pytest.mark.parametrize("option", ["--only", "--accept-smaller"])
def test_unknown_table_name_is_refused(run, option):
    with pytest.raises(SystemExit):
        run({"Good": GOOD}, option, "Godo")
    assert not run.file("Good").exists()


def test_list_has_no_double_files_or_pages():
    tables = json.loads((ROOT / "tables" / "tables.json").read_text(encoding="utf-8"))
    for key in ("file", "page"):
        values = [table[key] for table in tables.values()]
        assert len(values) == len(set(values))
    for table in tables.values():
        assert (ROOT / "tables" / f"{table['script']}.py").is_file() and (ROOT / table["file"]).is_file()


@pytest.mark.skipif(not GAME_FILES.is_dir(), reason="needs IcarusWiki/Data next to this repo")
def test_real_game_files(tmp_path):
    assert generator.main(["--in-dir", str(GAME_FILES), "--out-dir", str(tmp_path)]) == 0
    assert (tmp_path / "generated" / "OreDistributionData.lua").is_file()
    assert (tmp_path / "generated" / "tables" / "Weather.lua").is_file()
