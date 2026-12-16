"""Интеграционный тест book_room на настоящей SQLAlchemy-сессии."""

from datetime import datetime

import pytest

from app.models import Booking, Room
from app.repositories import BookingRepository, RoomRepository
from app.service import book_room


@pytest.mark.integration
def test_book_room_persists_booking_in_database(db_session):
    room = Room(name="Интеграционная", capacity=8)
    db_session.add(room)
    db_session.flush()

    start = datetime(2026, 1, 1, 12, 0)
    end = datetime(2026, 1, 1, 13, 0)
    created = book_room(
        room.id,
        "Тестовый организатор",
        start,
        end,
        RoomRepository(db_session),
        BookingRepository(db_session),
    )

    stored = db_session.query(Booking).filter(Booking.id == created.id).one()
    assert stored.room_id == room.id
    assert stored.start_time == start
    assert stored.end_time == end
