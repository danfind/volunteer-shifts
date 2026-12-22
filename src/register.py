from datetime import datetime, timedelta

VOLUNTEERS = {"V01", "V02"}
GAP = timedelta(minutes=15)


def interval(start, end):
    return datetime.fromisoformat(start), datetime.fromisoformat(end)


SHIFTS = {
    "S01": ("Регистрация участников", *interval("2027-01-15 09:00", "2027-01-15 12:00")),
    "S02": ("Сопровождение гостей", *interval("2027-01-15 11:00", "2027-01-15 14:00")),
    "S03": ("Работа на площадке", *interval("2027-01-15 12:00", "2027-01-15 15:00")),
    "S04": ("Информационный стенд", *interval("2027-01-16 09:00", "2027-01-16 12:00")),
    "S05": ("Подготовка площадки", *interval("2027-01-15 08:00", "2027-01-15 13:00")),
    "S06": ("Выдача инвентаря", *interval("2027-01-15 12:15", "2027-01-15 15:15")),
}


def catalog_by_date(date_text):
    date = datetime.strptime(date_text, "%d.%m.%Y").date()
    return sorted(
        (sid for sid, (_, start, _) in SHIFTS.items() if start.date() == date),
        key=lambda sid: SHIFTS[sid][1],
    )


def card(shift_id):
    title, start, end = SHIFTS[shift_id]
    return f"{shift_id} | {title} | {start:%d.%m %H:%M} – {end:%d.%m %H:%M}"


def find_conflict(volunteer_id, shift_id, bookings, shifts=SHIFTS):
    _, start, end = shifts[shift_id]
    for v, old_id in sorted(bookings):
        if v != volunteer_id:
            continue
        _, old_start, old_end = shifts[old_id]
        if start < old_end + GAP and old_start < end + GAP:
            pause = max(start - old_end, old_start - end)
            return old_id, pause
    return None


def register(volunteer_id, shift_id, bookings, shifts=SHIFTS):
    if volunteer_id not in VOLUNTEERS or shift_id not in shifts:
        return "INVALID"
    if (volunteer_id, shift_id) in bookings:
        return "DUPLICATE"
    if find_conflict(volunteer_id, shift_id, bookings, shifts):
        return "CONFLICT"
    bookings.add((volunteer_id, shift_id))
    return "OK"
