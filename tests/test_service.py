import unittest
from src.repository import MemoryStore
from src.service import VolunteerService


class ServiceTest(unittest.TestCase):
    def setUp(self):
        self.bookings = {("V01", "S01")}
        self.service = VolunteerService(MemoryStore(self.bookings))

    def test_check_does_not_write(self):
        self.assertEqual(self.service.check_availability("V01", "S06").code, "OK")
        self.assertEqual(self.bookings, {("V01", "S01")})

    def test_conflict_details(self):
        result = self.service.register_shift("V01", "S02")
        self.assertEqual((result.code, result.conflict_id, result.gap_minutes),
                         ("CONFLICT", "S01", -60))
        self.assertEqual(self.bookings, {("V01", "S01")})

    def test_short_gap_details(self):
        result = self.service.check_availability("V01", "S03")
        self.assertEqual((result.code, result.conflict_id, result.gap_minutes),
                         ("CONFLICT", "S01", 0))

    def test_registration_and_repeat(self):
        result = self.service.register_shift("V01", "S06")
        self.assertEqual((result.code, result.shift_ids), ("OK", ("S06",)))
        self.assertEqual(self.service.register_shift("V01", "S06").code, "DUPLICATE")
        self.assertEqual(self.service.my_shifts("V01").shift_ids, ("S01", "S06"))

    def test_other_volunteer(self):
        self.assertEqual(self.service.register_shift("V02", "S02").code, "OK")
        self.assertEqual(self.service.my_shifts("V01").shift_ids, ("S01",))
        self.assertEqual(self.service.my_shifts("V02").shift_ids, ("S02",))

    def test_coordinator_forbidden(self):
        self.assertEqual(self.service.register_shift("C01", "S04").code, "FORBIDDEN")
        self.assertEqual(self.service.my_shifts("C01").code, "FORBIDDEN")
        self.assertEqual(self.bookings, {("V01", "S01")})

    def test_invalid_input(self):
        self.assertEqual(self.service.catalog("31.02.2027").code, "INVALID")
        self.assertEqual(self.service.register_shift("V99", "S01").code, "INVALID")
        self.assertEqual(self.service.register_shift("V01", "S99").code, "INVALID")
        self.assertEqual(self.service.shift_card("S99"), ("INVALID", None))
        self.assertEqual(self.service.my_shifts("V99").code, "INVALID")

    def test_catalog_and_card(self):
        result = self.service.catalog("16.01.2027")
        self.assertEqual((result.code, result.shift_ids), ("OK", ("S04",)))
        self.assertEqual(self.service.shift_card("S04")[0], "OK")
        self.assertEqual(self.service.catalog("17.01.2027").shift_ids, ())
