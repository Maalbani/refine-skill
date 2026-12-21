import copy
import random
import unittest

from availability import FORMAT_VERSION, label, merge_windows


def row(start=0, end=1, room="A", state="open"):
    return {"state": state, "room": room, "start": start, "end": end}


class AvailabilityTests(unittest.TestCase):
    def test_merge_order_duration_and_immutability(self):
        rows = [row(20, 30, "a"), row(30, 40), row(0, 10, " A "),
                row(10, 30), row(4, 5), row(0, 10), row(50, 60)]
        original = copy.deepcopy(rows)
        self.assertEqual(merge_windows(iter(rows)), [
            {"room": "A", "windows": [[0, 40], [50, 60]], "minutes": 50},
            {"room": "a", "windows": [[20, 30]], "minutes": 10},
        ])
        self.assertEqual(rows, original)

    def test_empty_and_cancelled(self):
        self.assertEqual(merge_windows([]), [])
        self.assertEqual(merge_windows([{"state": "cancelled"}]), [])
        self.assertEqual(merge_windows([row(state="cancelled", room=None, end=False)]), [])

    def test_invalid_open_rows(self):
        invalid = [row(room=" "), row(room=None), row(room=5),
                   row(start=-1), row(end=1441), row(start=1, end=1),
                   row(start=2, end=1), row(start=False), row(end=True),
                   row(start=0.0), row(end=1.0), row(start="0"),
                   row(state="closed"), row(state="Cancelled"), {},
                   {"state": "open"}]
        for value in invalid:
            with self.subTest(value=value), self.assertRaises(ValueError):
                merge_windows([value])

    def test_day_boundaries_and_api(self):
        self.assertEqual(merge_windows([row(0, 1440)])[0]["minutes"], 1440)
        self.assertEqual(FORMAT_VERSION, "windows-v1")
        self.assertEqual(label(" A "), "Room  A ")

    def test_union_against_minute_coverage(self):
        rng = random.Random(37)
        for _ in range(100):
            intervals = [sorted(rng.sample(range(61), 2)) for _ in range(20)]
            expected = {minute for start, end in intervals for minute in range(start, end)}
            result = merge_windows(row(start, end) for start, end in intervals)[0]
            actual = {minute for start, end in result["windows"] for minute in range(start, end)}
            self.assertEqual(actual, expected)
            self.assertEqual(result["minutes"], len(expected))
            for previous, current in zip(result["windows"], result["windows"][1:]):
                self.assertLess(previous[1], current[0])


if __name__ == "__main__":
    unittest.main()
