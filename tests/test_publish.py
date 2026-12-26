"""Run with: python -m pytest tests"""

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
