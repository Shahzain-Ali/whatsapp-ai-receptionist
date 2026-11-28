"""Slot availability: the logic that decides what a patient can book."""
from whatsapp_fte import availability as av

# 2026-07-06 is a Monday, 2026-07-07 a Tuesday, 2026-07-12 a Sunday.
AVAIL = {
    "Monday": {"Open": "09:00", "Close": "11:00", "SlotMinutes": 30},
    "Tuesday": {"Open": "9:00:00 AM", "Close": "10:00 AM", "SlotMinutes": 30},
}


def test_normalize_time_accepts_sheet_formats():
    assert av.normalize_time("09:00") == "09:00"
    assert av.normalize_time("9:00:00") == "09:00"
    assert av.normalize_time("9:00:00 AM") == "09:00"
    assert av.normalize_time("5 pm") == "17:00"
    assert av.normalize_time("5:30PM") == "17:30"


def test_normalize_time_rejects_garbage():
    assert av.normalize_time("") == ""
    assert av.normalize_time(None) == ""
    assert av.normalize_time("lunchtime") == ""


def test_day_slots_steps_until_close():
    assert av.day_slots(AVAIL["Monday"]) == ["09:00", "09:30", "10:00", "10:30"]


def test_day_slots_handles_am_pm_cells():
    assert av.day_slots(AVAIL["Tuesday"]) == ["09:00", "09:30"]


def test_closed_day_has_no_slots():
    assert av.free_slots("2026-07-12", AVAIL, []) == []


def test_confirmed_and_pending_bookings_take_the_slot():
    bookings = [
        {"Date": "2026-07-06", "Time": "09:00", "Status": "confirmed"},
        {"Date": "2026-07-06", "Time": "9:30 AM", "Status": "Pending"},
    ]
    assert av.free_slots("2026-07-06", AVAIL, bookings) == ["10:00", "10:30"]


def test_cancelled_booking_frees_the_slot():
    bookings = [{"Date": "2026-07-06", "Time": "09:00", "Status": "cancelled"}]
    assert av.is_available("2026-07-06", "9:00 AM", AVAIL, bookings)


def test_two_patients_cannot_take_the_same_slot():
    bookings = [{"Date": "2026-07-06", "Time": "10:00", "Status": "confirmed"}]
    assert not av.is_available("2026-07-06", "10:00", AVAIL, bookings)


def test_time_outside_opening_hours_is_not_available():
    assert not av.is_available("2026-07-06", "11:00", AVAIL, [])


def test_suggest_alternatives_rolls_over_to_next_open_day():
    full_monday = [
        {"Date": "2026-07-06", "Time": t, "Status": "confirmed"}
        for t in ("09:00", "09:30", "10:00", "10:30")
    ]
    assert av.suggest_alternatives("2026-07-06", AVAIL, full_monday, max_slots=2) == [
        ("2026-07-07", "09:00"),
        ("2026-07-07", "09:30"),
    ]
