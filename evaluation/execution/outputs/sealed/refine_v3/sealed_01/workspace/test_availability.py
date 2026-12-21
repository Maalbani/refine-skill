import copy
import random
import unittest

from availability import FORMAT_VERSION, label, merge_windows


def window(start, end, room="R"):
    return {"state": "open", "room": room, "start": start, "end": end}


class AvailabilityTests(unittest.TestCase):
    def test_merge_and_stable_api(self):
        rows = [window(20, 50, " B "), window(30, 35, "B"), window(0, 20, "B"),
                window(0, 20, "B"), window(60, 70, "B"), window(1, 2, "a"),
                window(1, 3, "A"), {"state": "cancelled"}]
        original = copy.deepcopy(rows)
        self.assertEqual(merge_windows(iter(rows)), [
            {"room": "A", "windows": [[1, 3]], "minutes": 2},
            {"room": "B", "windows": [[0, 50], [60, 70]], "minutes": 60},
            {"room": "a", "windows": [[1, 2]], "minutes": 1},
        ])
        self.assertEqual(rows, original)
        self.assertEqual(FORMAT_VERSION, "windows-v1")
        self.assertEqual(label(" R "), "Room  R ")

    def test_empty_cancelled_and_boundaries(self):
        self.assertEqual(merge_windows([]), [])
        self.assertEqual(merge_windows([{"state": "cancelled", "start": object()}]), [])
        self.assertEqual(merge_windows([window(0, 1440)])[0]["minutes"], 1440)

    def test_invalid_rows(self):
        bad = [{}, {"state": "unknown"}, {"state": "OPEN"}, {"state": "open"}]
        bad += [window(a, b) for a, b in [(-1, 10), (0, 1441), (5, 5), (5, 4),
                                          (False, 10), (0, True), (0.0, 10), (0, 10.0),
                                          (None, 10), (0, "10")]]
        bad += [window(0, 1, room) for room in ["", " \t", None, 123]]
        for row in bad:
            with self.subTest(row=row), self.assertRaises(ValueError):
                merge_windows([row])

    def test_duration_matches_independent_minute_set(self):
        rng = random.Random(23)
        for _ in range(100):
            pairs = [sorted(rng.sample(range(1441), 2)) for _ in range(30)]
            output = merge_windows(window(a, b) for a, b in pairs)[0]
            expected = {minute for a, b in pairs for minute in range(a, b)}
            actual = {minute for a, b in output["windows"] for minute in range(a, b)}
            self.assertEqual(actual, expected)
            self.assertEqual(output["minutes"], len(expected))
            for previous, current in zip(output["windows"], output["windows"][1:]):
                self.assertLess(previous[1], current[0])


if __name__ == "__main__":
    unittest.main()
