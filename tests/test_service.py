"""Доменные тесты book_room: проверяем правила без реальной базы."""

from datetime import datetime

import pytest

from app.service import book_room


def dt(hour: int, minute: int = 0) -> datetime:
    return datetime(2026, 1, 1, hour, minute)


@pytest.mark.unit
def test_book_room_adds_booking_when_slot_is_free(room, fake_rooms, fake_bookings):
    result = book_room(1, "Анна", dt(12), dt(13), fake_rooms, fake_bookings)

    assert result in fake_bookings.added
    assert len(fake_bookings.added) == 1
    assert result.room_id == 1
    assert result.organizer == "Анна"
    assert result.start_time == dt(12)
    assert result.end_time == dt(13)


@pytest.mark.unit
def test_book_room_raises_lookup_error_for_missing_room(fake_rooms, fake_bookings):
    before = list(fake_bookings.added)

    with pytest.raises(LookupError):
        book_room(999, "Анна", dt(12), dt(13), fake_rooms, fake_bookings)

    assert fake_bookings.added == before


@pytest.mark.unit
@pytest.mark.parametrize(
    ("start", "end"),
    [(dt(12), dt(12)), (dt(13), dt(12))],
    ids=["equal", "start-after-end"],
)
def test_book_room_rejects_invalid_interval(start, end, room, fake_rooms, fake_bookings):
    before = list(fake_bookings.added)

    with pytest.raises(ValueError):
        book_room(room.id, "Анна", start, end, fake_rooms, fake_bookings)

    assert fake_bookings.added == before


@pytest.mark.unit
@pytest.mark.parametrize(
    ("start", "end", "should_overlap"),
    [
        (dt(9), dt(10), False),       # касается левой границы
        (dt(11), dt(12), False),      # касается правой границы
        (dt(10, 30), dt(11, 30), True),
        (dt(9, 30), dt(10, 30), True),
        (dt(10), dt(11), True),       # полное совпадение
        (dt(9), dt(12), True),        # новый интервал покрывает старый
        (dt(10, 15), dt(10, 45), True),  # новый интервал внутри старого
    ],
    ids=[
        "ends-at-existing-start",
        "starts-at-existing-end",
        "partial-overlap-right",
        "partial-overlap-left",
        "exact-match",
        "covers-existing",
        "inside-existing",
    ],
)
def test_book_room_overlap_boundaries(
    start, end, should_overlap, room, fake_rooms, fake_bookings
):
    existing = book_room(1, "Существующее", dt(10), dt(11), fake_rooms, fake_bookings)
    before = list(fake_bookings.added)

    if should_overlap:
        with pytest.raises(ValueError):
            book_room(1, "Новое", start, end, fake_rooms, fake_bookings)
        assert fake_bookings.added == before
    else:
        created = book_room(1, "Новое", start, end, fake_rooms, fake_bookings)
        assert created in fake_bookings.added
        assert len(fake_bookings.added) == len(before) + 1
        assert existing in fake_bookings.added
