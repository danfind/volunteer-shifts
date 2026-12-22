from datetime import datetime
from .models import Result
from .conflicts import find_conflict


class VolunteerService:
    def __init__(self, store):
        self.store = store

    def catalog(self, date_text):
        try:
            date = datetime.strptime(date_text, "%d.%m.%Y").date()
        except (ValueError, TypeError):
            return Result("INVALID")
        return Result("OK", self.store.shifts_on(date))

    def shift_card(self, shift_id):
        shift = self.store.shift(shift_id)
        if shift is None:
            return "INVALID", None
        return "OK", shift

    def check_availability(self, volunteer, shift_id):
        role = self.store.role(volunteer)
        shift = self.store.shift(shift_id)
        if role is None or shift is None:
            return Result("INVALID")
        if role != "volunteer":
            return Result("FORBIDDEN")
        if self.store.has_booking(volunteer, shift_id):
            return Result("DUPLICATE")
        _, start, end = shift
        if start >= end:
            return Result("INVALID")
        existing = [(sid, *self.store.shift(sid)[1:])
                    for sid in self.store.bookings_for(volunteer)]
        conflict = find_conflict(start, end, existing)
        if conflict:
            old_id, pause = conflict
            return Result("CONFLICT", conflict_id=old_id,
                          gap_minutes=int(pause.total_seconds() // 60))
        return Result("OK")

    def register_shift(self, volunteer, shift_id):
        result = self.check_availability(volunteer, shift_id)
        if result.code == "OK":
            self.store.add_booking(volunteer, shift_id)
            return Result("OK", (shift_id,))
        return result

    def my_shifts(self, volunteer):
        role = self.store.role(volunteer)
        if role is None:
            return Result("INVALID")
        if role != "volunteer":
            return Result("FORBIDDEN")
        return Result("OK", self.store.bookings_for(volunteer))
