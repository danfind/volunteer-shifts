"""ЛР № 1, вариант 35. Проверка записи волонтёра на смену."""
from datetime import datetime

VOLUNTEERS = {"V01", "V02"}


def interval(start, end):
    return datetime.fromisoformat(start), datetime.fromisoformat(end)


SHIFTS = {
    "S01": interval("2027-01-15 09:00", "2027-01-15 12:00"),
    "S02": interval("2027-01-15 11:00", "2027-01-15 14:00"),
    "S03": interval("2027-01-15 12:00", "2027-01-15 15:00"),
    "S04": interval("2027-01-16 09:00", "2027-01-16 12:00"),
    "S05": interval("2027-01-15 08:00", "2027-01-15 13:00"),
}


def register(volunteer_id, shift_id, bookings):
    """Проверить и добавить пару идентификаторов; при отказе не менять bookings."""
    if volunteer_id not in VOLUNTEERS or shift_id not in SHIFTS:  # Б1
        return "INVALID"
    if (volunteer_id, shift_id) in bookings:                      # Б2
        return "DUPLICATE"
    start, end = SHIFTS[shift_id]
    for v, old_id in bookings:                                   # Б3
        if v != volunteer_id:
            continue
        old_start, old_end = SHIFTS[old_id]
        if start < old_end and old_start < end:                   # Б4
            return "CONFLICT"
    bookings.add((volunteer_id, shift_id))                        # Б5
    return "OK"                                                   # Б6


def run_tests():
    base = {("V01", "S01")}
    cases = [
        ("T01", "V01", "S04", "OK"),
        ("T02", "V01", "S02", "CONFLICT"),
        ("T03", "V01", "S03", "OK"),
        ("T04", "V01", "S01", "DUPLICATE"),
        ("T05", "V01", "", "INVALID"),
        ("T06", "V02", "S02", "OK"),
        ("T07", "V01", "S05", "CONFLICT"),
        ("T08", "V99", "S04", "INVALID"),
    ]
    for test_id, volunteer, shift, expected in cases:
        bookings = base.copy()
        result = register(volunteer, shift, bookings)
        expected_bookings = base | {(volunteer, shift)} if expected == "OK" else base
        assert result == expected and bookings == expected_bookings, test_id
        print(f"{test_id}: {result}; записей: {len(bookings)}; PASS")
    print(f"Пройдено: {len(cases)}/{len(cases)}")


if __name__ == "__main__":
    run_tests()
