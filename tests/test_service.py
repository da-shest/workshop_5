"""Доменные тесты book_room. Допишите тесты по TODO ниже."""

from datetime import datetime

import pytest

from app.models import Booking
from app.service import book_room


@pytest.mark.unit
def test_book_room_free_slot_adds_booking(room, fake_rooms, fake_bookings):
    start = datetime(2026, 1, 10, 10, 0)
    end = datetime(2026, 1, 10, 11, 0)
    before = list(fake_bookings.added)

    booking = book_room(
        room_id=room.id,
        organizer="Анна",
        start=start,
        end=end,
        rooms=fake_rooms,
        bookings=fake_bookings,
    )

    assert booking.room_id == room.id
    assert booking.organizer == "Анна"
    assert booking.start_time == start
    assert booking.end_time == end
    assert fake_bookings.added == before + [booking]


@pytest.mark.unit
def test_book_room_missing_room_raises_and_keeps_bookings(fake_rooms, fake_bookings):
    before = list(fake_bookings.added)

    with pytest.raises(LookupError):
        book_room(
            room_id=999999,
            organizer="Анна",
            start=datetime(2026, 1, 10, 10, 0),
            end=datetime(2026, 1, 10, 11, 0),
            rooms=fake_rooms,
            bookings=fake_bookings,
        )

    assert fake_bookings.added == before


@pytest.mark.unit
@pytest.mark.parametrize(
    ("start", "end"),
    [
        (datetime(2026, 1, 10, 10, 0), datetime(2026, 1, 10, 10, 0)),
        (datetime(2026, 1, 10, 12, 0), datetime(2026, 1, 10, 11, 0)),
    ],
    ids=["equal_bounds", "start_after_end"],
)
def test_book_room_invalid_interval_raises_and_keeps_bookings(
    room, fake_rooms, fake_bookings, start, end
):
    before = list(fake_bookings.added)

    with pytest.raises(ValueError):
        book_room(
            room_id=room.id,
            organizer="Анна",
            start=start,
            end=end,
            rooms=fake_rooms,
            bookings=fake_bookings,
        )

    assert fake_bookings.added == before


@pytest.mark.unit
@pytest.mark.parametrize(
    ("start_hm", "end_hm", "should_fail"),
    [
        ((9, 0), (10, 0), False),
        ((11, 0), (12, 0), False),
        ((10, 30), (11, 30), True),
        ((9, 30), (10, 30), True),
        ((10, 0), (11, 0), True),
        ((9, 0), (12, 0), True),
        ((10, 15), (10, 45), True),
    ],
    ids=[
        "touch_before",
        "touch_after",
        "overlap_right",
        "overlap_left",
        "exact_match",
        "covers_existing",
        "inside_existing",
    ],
)
def test_book_room_overlap_boundaries(
    room, fake_rooms, fake_bookings, start_hm, end_hm, should_fail
):
    existing = Booking(
        room_id=room.id,
        organizer="Базовая",
        start_time=datetime(2026, 1, 10, 10, 0),
        end_time=datetime(2026, 1, 10, 11, 0),
    )
    fake_bookings.add(existing)
    before = list(fake_bookings.added)

    start = datetime(2026, 1, 10, start_hm[0], start_hm[1])
    end = datetime(2026, 1, 10, end_hm[0], end_hm[1])

    if should_fail:
        with pytest.raises(ValueError):
            book_room(
                room_id=room.id,
                organizer="Конфликт",
                start=start,
                end=end,
                rooms=fake_rooms,
                bookings=fake_bookings,
            )
        assert fake_bookings.added == before
    else:
        created = book_room(
            room_id=room.id,
            organizer="Сосед",
            start=start,
            end=end,
            rooms=fake_rooms,
            bookings=fake_bookings,
        )
        assert fake_bookings.added == before + [created]
