"""
Data files: atomic saves, and damaged files never stop Sophia.
"""

import json

import pytest

from app.settings.json_files import read_json, write_json


def test_missing_and_empty_files_give_the_default(tmp_path):

    assert read_json(tmp_path / "missing.json", []) == []

    (tmp_path / "empty.json").write_text("   ")

    assert read_json(tmp_path / "empty.json", {}) == {}


def test_a_damaged_file_is_kept_aside_and_the_default_used(tmp_path):

    path = tmp_path / "notes.json"
    path.write_text('{"notes": [')

    assert read_json(path, {}) == {}

    assert not path.exists()

    kept = list(tmp_path.glob("notes.corrupt-*.json"))

    assert len(kept) == 1 and kept[0].read_text() == '{"notes": ['


def test_data_of_the_wrong_kind_counts_as_damaged(tmp_path):

    path = tmp_path / "memories.json"
    path.write_text('{"not": "a list"}')

    assert read_json(path, []) == []
    assert list(tmp_path.glob("memories.corrupt-*.json"))


def test_saves_are_complete_and_leave_no_temporary_files(tmp_path):

    path = tmp_path / "sub" / "data.json"

    write_json(path, {"text": "naïve ☕"})

    assert json.loads(path.read_text(encoding="utf-8")) == {"text": "naïve ☕"}
    assert [p.name for p in path.parent.iterdir()] == ["data.json"]


def test_a_failed_save_keeps_the_previous_version(tmp_path):

    path = tmp_path / "data.json"

    write_json(path, {"version": 1})

    with pytest.raises(TypeError):
        write_json(path, {"version": object()})

    assert json.loads(path.read_text()) == {"version": 1}
    assert [p.name for p in tmp_path.iterdir()] == ["data.json"]


def test_sophia_starts_with_damaged_history(tmp_path, monkeypatch):

    from app.memory.memory_storage import MemoryStorage
    from app.memory.profile_storage import ProfileStorage

    monkeypatch.setattr(MemoryStorage, "FILE_NAME", tmp_path / "memories.json")
    monkeypatch.setattr(ProfileStorage, "FILE_NAME", tmp_path / "profile.json")

    (tmp_path / "memories.json").write_text("[{")
    (tmp_path / "profile.json").write_text("{")

    assert MemoryStorage.load() == []
    assert ProfileStorage.load() == {}

    MemoryStorage.save([{"role": "user", "content": "hi"}])

    assert MemoryStorage.load() == [{"role": "user", "content": "hi"}]
