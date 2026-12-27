"""Run with: python -m pytest tests"""

import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import publish_wiki_modules as publisher

RIGHTS = ["bot", "edit", "createpage"]


@pytest.fixture
def publish(monkeypatch, tmp_path):
    """Run the publisher against a pretend wiki. Returns the edits it sent."""
    def run(pages, *options, rights=RIGHTS):
        edits = []

        def request(self, params, *, post):
            if params["action"] == "login":
                return {"login": {"result": "Success"}}
            if params["action"] == "edit":
                edits.append(params)
                return {"edit": {"result": "Success"}}
            if params.get("meta") == "tokens":
                return {"query": {"tokens": {"logintoken": "a", "csrftoken": "b"}}}
            if params.get("meta") == "userinfo":
                return {"query": {"userinfo": {"rights": rights}}}
            text = pages.get(params["titles"])
            if text is None:
                return {"query": {"pages": [{"missing": True}]}}
            return {"query": {"pages": [{"revisions": [{"slots": {"main": {"content": text}}}]}]}}

        file = tmp_path / "Data.lua"
        file.write_text("return 1\n", encoding="utf-8")
        monkeypatch.setattr(publisher.MediaWikiClient, "request", request)
        monkeypatch.setenv(publisher.USERNAME_ENV, "Someone@bot")
        monkeypatch.setenv(publisher.PASSWORD_ENV, "not a real password")
        monkeypatch.setattr(sys, "argv", ["publish", "--summary", "s", "--map", f"{file}=Module:New/Data", *options])
        run.edits = edits
        publisher.main()
        return edits
    return run


def test_missing_page_is_refused(publish, capsys):
    with pytest.raises(SystemExit):
        publish({})
    assert publish.edits == [] and "does not exist: Module:New/Data" in capsys.readouterr().err


def test_missing_page_is_created_when_allowed(publish):
    [edit] = publish({}, "--allow-create", "Module:New/Data")
    assert (edit["title"], edit["text"], edit["createonly"]) == ("Module:New/Data", "return 1\n", "1")
    assert "nocreate" not in edit and edit["assert"] == "bot"


def test_existing_page_is_never_recreated(publish):
    [edit] = publish({"Module:New/Data": "return 0"}, "--allow-create", "Module:New/Data")
    assert edit["nocreate"] == "1" and "createonly" not in edit


def test_unchanged_page_is_skipped(publish):
    assert publish({"Module:New/Data": "return 1\n"}) == []


def test_allowing_a_page_that_is_not_published_is_refused(publish, capsys):
    with pytest.raises(SystemExit):
        publish({}, "--allow-create", "Module:Nwe/Data")
    assert publish.edits == [] and "Module:Nwe/Data" in capsys.readouterr().err


def test_missing_right_is_explained(publish, capsys):
    with pytest.raises(SystemExit):
        publish({}, "--allow-create", "Module:New/Data", rights=["bot", "edit"])
    assert publish.edits == [] and "createpage" in capsys.readouterr().err


@pytest.fixture
def tables(tmp_path):
    """Write a list of tables, with a file for each unless it is None. Returns the option for the publisher."""
    def write(entries):
        for name, (page, text) in entries.items():
            if text is not None:
                (tmp_path / f"{name}.lua").write_text(text, encoding="utf-8")
        entries = {name: {"script": name, "file": str(tmp_path / f"{name}.lua"), "page": page} for name, (page, _) in entries.items()}
        (tmp_path / "tables.json").write_text(json.dumps(entries), encoding="utf-8")
        return "--tables", str(tmp_path / "tables.json")
    return write


def test_tables_are_published_and_created(publish, tables):
    option = tables({"A": ("Module:T/A", "return 2\n"), "B": ("Module:T/B", "return 3\n")})
    edits = publish({"Module:New/Data": "return 1\n", "Module:T/B": "old"}, *option)
    assert [(edit["title"], edit["text"], "createonly" in edit) for edit in edits] == [
        ("Module:T/A", "return 2\n", True), ("Module:T/B", "return 3\n", False)]


def test_tables_do_not_allow_creating_other_pages(publish, tables):
    with pytest.raises(SystemExit):
        publish({}, *tables({"A": ("Module:T/A", "return 2\n")}))
    assert publish.edits == []


def test_page_in_map_and_tables_is_refused(publish, tables, capsys):
    with pytest.raises(SystemExit):
        publish({"Module:New/Data": "old"}, *tables({"A": ("Module:New/Data", "return 2\n")}))
    assert publish.edits == [] and "Module:New/Data" in capsys.readouterr().err


def test_missing_table_file_does_not_stop_the_others(publish, tables, capsys):
    option = tables({"Gone": ("Module:T/Gone", None), "B": ("Module:T/B", "return 3\n")})
    with pytest.raises(SystemExit) as stopped:
        publish({"Module:New/Data": "old"}, *option)
    assert stopped.value.code == 1 and "Gone.lua" in capsys.readouterr().err
    assert [edit["title"] for edit in publish.edits] == ["Module:New/Data", "Module:T/B"]


def test_guide_lists_every_published_page():
    root = Path(__file__).resolve().parents[1]
    guide = (root / "docs" / "publishing.md").read_text(encoding="utf-8")
    pages = {}
    for name in ("publish-lua-data.yml", "publish-lua-js-css.yml"):
        workflow = (root / ".github" / "workflows" / name).read_text(encoding="utf-8")
        titles = dict(re.findall(r'^  (\w+): "(.+)"$', workflow, re.M))
        pages.update({file: titles[variable] for file, variable in re.findall(r'--map "([^"=]+)=\$\{(\w+)\}"', workflow)})
    assert "gadgets/treeCore.js" in pages

    rows = [line for line in guide.splitlines() if line.startswith("| `")]
    for file, page in pages.items():
        assert any(f"`{file}`" in row and (f"[{page}]" in row or f"`{page}`" in row) for row in rows), f"{file} -> {page}"
