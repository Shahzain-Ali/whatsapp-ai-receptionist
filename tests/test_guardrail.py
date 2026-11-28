"""The before_tool_callback guardrail that stops duplicate bookings."""
from types import SimpleNamespace

import pytest

from whatsapp_fte import booking_store, webhook_agent


def _tool(name):
    return SimpleNamespace(name=name)


def _ctx(phone):
    return SimpleNamespace(state={"customer_phone": phone})


@pytest.fixture(autouse=True)
def no_sheet(monkeypatch):
    booking_store._pending.clear()
    monkeypatch.setattr(webhook_agent.sheets_client, "has_upcoming_booking", lambda phone: False)
    yield
    booking_store._pending.clear()


def test_other_tools_are_never_blocked():
    booking_store.add_pending("Ali", "111", "2026-07-06", "10:00")
    assert webhook_agent._block_duplicate_booking(_tool("check_slot"), {}, _ctx("111")) is None


def test_first_booking_is_allowed():
    assert webhook_agent._block_duplicate_booking(
        _tool("create_booking_request"), {}, _ctx("111")) is None


def test_pending_booking_blocks_a_second_one():
    booking_store.add_pending("Ali", "111", "2026-07-06", "10:00")
    result = webhook_agent._block_duplicate_booking(
        _tool("create_booking_request"), {}, _ctx("111"))
    assert result["status"] == "duplicate"


def test_upcoming_booking_in_sheet_blocks_a_second_one(monkeypatch):
    monkeypatch.setattr(webhook_agent.sheets_client, "has_upcoming_booking", lambda phone: phone == "111")
    result = webhook_agent._block_duplicate_booking(
        _tool("create_booking_request"), {}, _ctx("111"))
    assert result["status"] == "duplicate"
