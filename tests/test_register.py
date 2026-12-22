import unittest
import subprocess
import sys
from src.register import SHIFTS, interval, register, catalog_by_date, card

# Только для проверки границ; в пользовательском каталоге этих записей нет.
TEST_SHIFTS = {
    **SHIFTS,
    "S07": ("14 минут после", *interval("2027-01-15 12:14", "2027-01-15 15:14")),
    "S08": ("15 минут до", *interval("2027-01-15 06:00", "2027-01-15 08:45")),
    "S09": ("14 минут до", *interval("2027-01-15 06:00", "2027-01-15 08:46")),
    "S10": ("До полуночи", *interval("2027-01-15 23:00", "2027-01-16 00:00")),
    "S11": ("14 минут после полуночи", *interval("2027-01-16 00:14", "2027-01-16 01:14")),
    "S12": ("15 минут после полуночи", *interval("2027-01-16 00:15", "2027-01-16 01:15")),
}


class RegistrationTest(unittest.TestCase):
    def check(self, volunteer, shift, expected, existing="S01"):
        bookings = {("V01", existing)}
        before = bookings.copy()
        self.assertEqual(register(volunteer, shift, bookings, TEST_SHIFTS), expected)
        if expected == "OK":
            self.assertEqual(bookings, before | {(volunteer, shift)})
        else:
            self.assertEqual(bookings, before)

    def test_01_free_day(self):
        self.check("V01", "S04", "OK")

    def test_02_overlap(self):
        self.check("V01", "S02", "CONFLICT")

    def test_03_touching(self):
        self.check("V01", "S03", "CONFLICT")

    def test_04_duplicate(self):
        self.check("V01", "S01", "DUPLICATE")

    def test_05_empty_id(self):
        self.check("V01", "", "INVALID")

    def test_06_other_volunteer(self):
        self.check("V02", "S02", "OK")

    def test_07_containment(self):
        self.check("V01", "S05", "CONFLICT")

    def test_08_unknown_volunteer(self):
        self.check("V99", "S04", "INVALID")

    def test_09_gap_15_after(self):
        self.check("V01", "S06", "OK")

    def test_10_gap_14_after(self):
        self.check("V01", "S07", "CONFLICT")

    def test_11_gap_15_before(self):
        self.check("V01", "S08", "OK")

    def test_12_gap_14_before(self):
        self.check("V01", "S09", "CONFLICT")

    def test_13_midnight_14(self):
        self.check("V01", "S11", "CONFLICT", "S10")

    def test_14_midnight_15(self):
        self.check("V01", "S12", "OK", "S10")

    def test_15_catalog_and_card(self):
        self.assertIn("S01", catalog_by_date("15.01.2027"))
        self.assertNotIn("S04", catalog_by_date("15.01.2027"))
        self.assertNotIn("S07", catalog_by_date("15.01.2027"))
        self.assertEqual(catalog_by_date("16.01.2027"), ["S04"])
        self.assertIn("Регистрация участников", card("S01"))

    def run_app(self, commands):
        return subprocess.run(
            [sys.executable, "src/app.py"], input=commands, text=True,
            capture_output=True, check=True
        ).stdout

    def test_16_menu_success(self):
        output = self.run_app("1\n15.01.2027\nS06\nд\n2\n0\n")
        self.assertIn("Вы записаны.", output)
        self.assertIn("Всего: 2", output)

    def test_17_menu_conflict(self):
        output = self.run_app("1\n15.01.2027\nS03\nд\n2\n0\n")
        self.assertIn("Перерыв с S01: 0 мин. Нужно не менее 15 мин.", output)
        self.assertIn("Всего: 1", output)

    def test_18_multiple_actions(self):
        output = self.run_app(
            "1\n15.01.2027\nS06\nд\n"
            "1\n15.01.2027\nS06\nд\n"
            "1\n15.01.2027\nS02\nд\n"
            "2\n0\n"
        )
        self.assertIn("Вы уже записаны на эту смену.", output)
        self.assertIn("Пересечение со сменой S01.", output)
        self.assertIn("Всего: 2", output)


if __name__ == "__main__":
    unittest.main()
