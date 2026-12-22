from register import catalog_by_date, card, register, find_conflict


def book(volunteer, bookings):
    date = input("Дата (ДД.ММ.ГГГГ): ").strip()
    try:
        available = catalog_by_date(date)
    except ValueError:
        print("Неверная дата.")
        return
    if not available:
        print("На эту дату смен нет.")
        return
    for shift_id in available:
        print(card(shift_id))

    shift_id = input("Код смены (Enter — назад): ").strip().upper()
    if not shift_id:
        return
    if shift_id not in available:
        print("Смены с таким кодом нет на выбранную дату.")
        return
    print(card(shift_id))
    if input("Записаться? [д/н]: ").strip().lower() not in ("д", "да"):
        return

    result = register(volunteer, shift_id, bookings)
    messages = {
        "OK": "Вы записаны.",
        "INVALID": "Неверные данные.",
        "DUPLICATE": "Вы уже записаны на эту смену.",
    }
    if result == "CONFLICT":
        old_id, pause = find_conflict(volunteer, shift_id, bookings)
        minutes = int(pause.total_seconds() // 60)
        if minutes < 0:
            print(f"Пересечение со сменой {old_id}.")
        else:
            print(f"Перерыв с {old_id}: {minutes} мин. Нужно не менее 15 мин.")
    else:
        print(messages[result])


def main():
    volunteer = "V01"
    bookings = {(volunteer, "S01")}
    print("Волонтёр.Смена |", volunteer)
    while True:
        print("\n1. Каталог и запись\n2. Мои смены\n0. Выход")
        choice = input("Выберите пункт: ").strip()
        if choice == "0":
            break
        if choice == "1":
            book(volunteer, bookings)
        elif choice == "2":
            print("Мои смены:")
            ids = sorted(s for v, s in bookings if v == volunteer)
            for shift_id in ids:
                print(card(shift_id))
            print("Всего:", len(ids))
        else:
            print("Нет такого пункта.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nВыход.")
