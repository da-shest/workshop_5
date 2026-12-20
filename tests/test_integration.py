"""Интеграционный тест book_room на реальной базе. Допишите тест по TODO ниже."""

from datetime import datetime

import pytest
from sqlalchemy import select

from app.models import Room, Booking
from app.repositories import BookingRepository, RoomRepository
from app.service import book_room

@pytest.mark.integration
def test_book_room_persists_booking_in_postgres(db_session):
    room = Room(name="Переговорная для теста", capacity=8)
    db_session.add(room)
    db_session.flush()

    start = datetime(2026, 2, 1, 14, 0)
    end = datetime(2026, 2, 1, 15, 0)

    created = book_room(
        room_id=room.id,
        organizer="Мария",
        start=start,
        end=end,
        rooms=RoomRepository(db_session),
        bookings=BookingRepository(db_session),
    )
    db_session.flush()

    stored = db_session.scalars(
        select(Booking).where(Booking.id == created.id)
    ).one()

    assert stored.room_id == room.id
    assert stored.start_time == start
    assert stored.end_time == end
