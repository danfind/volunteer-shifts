# Поддержка запуска python src/app.py из корня проекта.
if not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.repository import MemoryStore
from src.service import VolunteerService


def card(service, shift_id):
    _, (title, start, end) = service.shift_card(shift_id)
    return f"{shift_id} | {title} | {start:%d.%m %H:%M} – {end:%d.%m %H:%M}"


def book(volunteer, service):
    date = input("Дата (ДД.ММ.ГГГГ): ").strip()
    result = service.catalog(date)
    available = result.shift_ids
    if result.code != "OK":
        print("Неверная дата.")
        return
    if not available:
        print("На эту дату смен нет.")
        return
    for shift_id in available:
        print(card(service, shift_id))

    shift_id = input("Код смены (Enter — назад): ").strip().upper()
    if not shift_id:
        return
    if shift_id not in available:
        print("Смены с таким кодом нет на выбранную дату.")
        return
    print(card(service, shift_id))
    if input("Записаться? [д/н]: ").strip().lower() not in ("д", "да"):
        return

    result = service.register_shift(volunteer, shift_id)
    messages = {
        "OK": "Вы записаны.",
        "INVALID": "Неверные данные.",
        "DUPLICATE": "Вы уже записаны на эту смену.",
        "FORBIDDEN": "Запись доступна только волонтёру.",
    }
    if result.code == "CONFLICT":
        old_id = result.conflict_id
        minutes = result.gap_minutes
        if minutes < 0:
            print(f"Пересечение со сменой {old_id}.")
        else:
            print(f"Перерыв с {old_id}: {minutes} мин. Нужно не менее 15 мин.")
    else:
        print(messages[result.code])


def main():
    volunteer = "V01"
    service = VolunteerService(MemoryStore({(volunteer, "S01")}))
    print("Волонтёр.Смена |", volunteer)
    while True:
        print("\n1. Каталог и запись\n2. Мои смены\n0. Выход")
        choice = input("Выберите пункт: ").strip()
        if choice == "0":
            break
        if choice == "1":
            book(volunteer, service)
        elif choice == "2":
            print("Мои смены:")
            ids = service.my_shifts(volunteer).shift_ids
            for shift_id in ids:
                print(card(service, shift_id))
            print("Всего:", len(ids))
        else:
            print("Нет такого пункта.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nВыход.")
