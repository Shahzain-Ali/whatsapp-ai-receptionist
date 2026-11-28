"""Pending bookings used by the optional owner-approval flow."""
import pytest

from whatsapp_fte import booking_store as store


@pytest.fixture(autouse=True)
def empty_store():
    store._pending.clear()
    yield
    store._pending.clear()


def test_new_booking_starts_pending():
    bid = store.add_pending("Ali", "923001234567", "2026-07-06", "10:00", "Checkup")
    booking = store.get(bid)
    assert booking["status"] == "pending"
    assert booking["appointment_time"] == "2026-07-06 at 10:00"


def test_same_phone_is_flagged_while_pending():
    store.add_pending("Ali", "923001234567", "2026-07-06", "10:00")
    assert store.has_pending_for_phone("923001234567")
    assert not store.has_pending_for_phone("923009999999")


def test_owner_reply_resolves_once():
    bid = store.add_pending("Ali", "923001234567", "2026-07-06", "10:00")
    assert store.resolve(bid, approved=True)["status"] == "approved"
    assert store.resolve(bid, approved=False) is None
    assert not store.has_pending_for_phone("923001234567")


def test_latest_pending_is_the_oldest_open_request():
    first = store.add_pending("Ali", "1", "2026-07-06", "09:00")
    second = store.add_pending("Sara", "2", "2026-07-06", "09:30")
    assert store.latest_pending_id() == first
    store.resolve(first, approved=False)
    assert store.latest_pending_id() == second
