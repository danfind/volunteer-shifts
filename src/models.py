from datetime import datetime
from dataclasses import dataclass

ROLES = {"volunteer": "Волонтёр", "coordinator": "Координатор"}
PROFILES = {"V01": "volunteer", "V02": "volunteer", "C01": "coordinator"}
VOLUNTEERS = {pid for pid, role in PROFILES.items() if role == "volunteer"}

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


@dataclass(frozen=True)
class Result:
    code: str
    shift_ids: tuple = ()
    conflict_id: str = ""
    gap_minutes: int = 0


