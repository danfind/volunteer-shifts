from .models import PROFILES, ROLES, SHIFTS


class MemoryStore:
    def __init__(self, bookings=None, shifts=SHIFTS):
        self._roles = dict(ROLES)
        self._profiles = dict(PROFILES)
        self._shifts = dict(shifts)
        self._bookings = set() if bookings is None else bookings

    def role(self, profile):
        role = self._profiles.get(profile)
        return role if role in self._roles else None

    def shift(self, shift_id):
        return self._shifts.get(shift_id)

    def shifts_on(self, date):
        return tuple(sorted(
            (sid for sid, (_, start, _) in self._shifts.items()
             if start.date() == date),
            key=lambda sid: (self._shifts[sid][1], sid)
        ))

    def bookings_for(self, volunteer):
        return tuple(sorted(sid for vid, sid in self._bookings if vid == volunteer))

    def has_booking(self, volunteer, shift_id):
        return (volunteer, shift_id) in self._bookings

    def add_booking(self, volunteer, shift_id):
        self._bookings.add((volunteer, shift_id))
