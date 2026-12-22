from .repository import MemoryStore
from .service import VolunteerService


def main():
    service = VolunteerService(MemoryStore({("V01", "S01")}))
    for shift in ("S02", "S03", "S06"):
        check = service.check_availability("V01", shift)
        print(f"Проверка {shift}: {check}")
        result = service.register_shift("V01", shift)
        print(f"Запись {shift}: {result}")
        print("Мои смены:", ", ".join(service.my_shifts("V01").shift_ids))


if __name__ == "__main__":
    main()
