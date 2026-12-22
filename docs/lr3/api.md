# Локальный API VolunteerService

| Метод | Вход | Успех | Ошибки |
|---|---|---|---|
| catalog | date_text ДД.ММ.ГГГГ | OK, shift_ids (может быть пустым) | INVALID |
| shift_card | shift_id | ("OK", (title,start,end)) | ("INVALID", None) |
| check_availability | volunteer, shift_id | OK, без записи | INVALID, FORBIDDEN, DUPLICATE, CONFLICT |
| register_shift | volunteer, shift_id | OK, shift_ids=(shift_id,) | как check_availability |
| my_shifts | volunteer | OK, shift_ids | INVALID, FORBIDDEN |

Все методы, кроме shift_card, возвращают неизменяемый Result:
code, shift_ids (кортеж), conflict_id (строка), gap_minutes (целое).
При CONFLICT задан ID конфликтующей смены; отрицательный gap означает
пересечение, 0..14 — недостаточный перерыв. При прочих кодах поля
conflict_id и gap_minutes не используются. Данные — синтетические,
времена локальные без часового пояса. Только register_shift меняет
хранилище, только при OK. Проверка при записи выполняется повторно.
Последовательный однопользовательский MVP — без транзакций и блокировок.

ER: Role (ключ role_id, название), Profile (ключ profile_id, FK role_id),
Shift (ключ shift_id, название, начало, конец), Booking (композитный PK
profile_id + shift_id, оба являются FK). Хранятся только записи волонтёров.
Связи 1:N; несуществующие ID и повторная пара отклоняются.
