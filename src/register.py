"""Совместимость с функциями и проверками ЛР2."""
from .models import SHIFTS, VOLUNTEERS, interval
from .conflicts import GAP, find_conflict as compare
from .repository import MemoryStore
from .service import VolunteerService


def catalog_by_date(date_text):
    result = VolunteerService(MemoryStore()).catalog(date_text)
    if result.code != "OK":
        raise ValueError("Неверная дата")
    return list(result.shift_ids)


def card(shift_id):
    title, start, end = SHIFTS[shift_id]
    return f"{shift_id} | {title} | {start:%d.%m %H:%M} – {end:%d.%m %H:%M}"


def find_conflict(volunteer_id, shift_id, bookings, shifts=SHIFTS):
    _, start, end = shifts[shift_id]
    existing = [(sid, *shifts[sid][1:]) for v, sid in sorted(bookings)
                if v == volunteer_id]
    return compare(start, end, existing)


def register(volunteer_id, shift_id, bookings, shifts=SHIFTS):
    service = VolunteerService(MemoryStore(bookings, shifts))
    return service.register_shift(volunteer_id, shift_id).code
