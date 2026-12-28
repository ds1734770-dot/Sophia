"""
The everyday folders she is told about, and asking before screen actions.
"""

from types import SimpleNamespace

import pytest

from app.actions.pending_action_manager import PendingActionManager
from app.agent.screen_agent import register_do_on_screen, register_skill_tools
from app.brain.tool_context import ToolContext
from app.config.settings import Settings
from app.context import system_profile
from app.tools.registry import Risk, ToolRegistry
from app.tools.screen_tools import autonomy_risk


@pytest.mark.parametrize("mac, expected", [(True, "home"), (False, "onedrive")])
def test_onedrive_folders_count_only_on_windows(tmp_path, monkeypatch, mac, expected):

    monkeypatch.setattr(system_profile, "IS_MAC", mac)

    (tmp_path / "Documents").mkdir()
    (tmp_path / "OneDrive" / "Documents").mkdir(parents=True)

    folder = {"home": tmp_path, "onedrive": tmp_path / "OneDrive"}[expected] / "Documents"

    assert system_profile.known_folders(tmp_path) == [f"Documents: {folder}"]


def test_she_asks_before_screen_actions_by_default(monkeypatch):

    monkeypatch.delenv("SCREEN_AUTONOMY", raising=False)

    assert Settings().screen_autonomy == "ask"

    monkeypatch.setenv("SCREEN_AUTONOMY", "auto")

    assert Settings().screen_autonomy == "auto"


@pytest.mark.parametrize("policy", [None, {}, {"autonomy": "ask"}])
def test_whatsapp_and_screen_tasks_wait_for_a_yes(policy):

    done = []

    registry = ToolRegistry()

    register_skill_tools(registry, SimpleNamespace(
        call=lambda contact, video: done.append("call"),
        message=lambda contact, text: done.append("message"),
    ), policy)

    register_do_on_screen(registry, SimpleNamespace(run=lambda task, context: done.append("task")), policy)

    context = ToolContext()
    context.pending_actions = PendingActionManager()

    for name, args in (
        ("whatsapp_message", {"contact": "Raj", "text": "hello"}),
        ("whatsapp_call", {"contact": "Raj"}),
        ("do_on_screen", {"task": "open the calculator"}),
    ):
        assert registry.execute(name, args, context).needs_confirmation

    assert done == []
    assert autonomy_risk(policy)({}) is Risk.CONFIRM
