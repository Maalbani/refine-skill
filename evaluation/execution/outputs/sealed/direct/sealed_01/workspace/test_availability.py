import copy
import unittest

from availability import FORMAT_VERSION, label, merge_windows


def window(start, end, room="A"):
    return {"state": "open", "room": room, "start": start, "end": end}


class AvailabilityTests(unittest.TestCase):
    def test_union_and_input_preservation(self):
        rows = [window(20, 40), window(5, 25, " A "), window(10, 15),
                window(5, 25), window(40, 45), window(50, 60)]
        original = copy.deepcopy(rows)
        self.assertEqual(merge_windows(iter(rows)), [
            {"room": "A", "windows": [[5, 45], [50, 60]], "minutes": 50}])
        self.assertEqual(rows, original)

    def test_sorting_and_day_boundaries(self):
        self.assertEqual(merge_windows([window(0, 1440, "a"), window(1, 2, "Z")]), [
            {"room": "Z", "windows": [[1, 2]], "minutes": 1},
            {"room": "a", "windows": [[0, 1440]], "minutes": 1440}])

    def test_empty_and_cancelled(self):
        self.assertEqual(merge_windows([]), [])
        self.assertEqual(merge_windows([{"state": "cancelled"},
                                       {"state": "cancelled", "room": None}]), [])

    def test_invalid_rows(self):
        rows = [{}, {"state": "Closed"}, {"state": "Cancelled"}, {"state": "open"}]
        rows.extend(window(start, end) for start, end in [
            (True, 10), (0, False), (1.0, 10), (0, 10.0),
            (-1, 10), (0, 1441), (5, 5), (10, 5), (None, 10), ("0", 10)])
        rows.extend(window(0, 10, room) for room in ["", " \t", None, 4])
        for row in rows:
            with self.subTest(row=row), self.assertRaises(ValueError):
                merge_windows([row])

    def test_public_api(self):
        self.assertEqual(FORMAT_VERSION, "windows-v1")
        self.assertEqual(label(" A "), "Room  A ")


if __name__ == "__main__":
    unittest.main()
