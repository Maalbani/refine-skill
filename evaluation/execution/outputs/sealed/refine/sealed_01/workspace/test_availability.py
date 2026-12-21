import copy
import random
import unittest

from availability import FORMAT_VERSION, label, merge_windows


def window(start, end, room=" Room "):
    return {"state": "open", "room": room, "start": start, "end": end}


class AvailabilityTests(unittest.TestCase):
    def test_merging_and_order_without_mutation(self):
        rows = [window(50, 80, "a"), window(20, 40), window(0, 20),
                window(10, 15), window(0, 20), window(41, 45),
                {"state": "cancelled"}]
        original = copy.deepcopy(rows)
        self.assertEqual(merge_windows(iter(rows)), [
            {"room": "Room", "windows": [[0, 40], [41, 45]], "minutes": 44},
            {"room": "a", "windows": [[50, 80]], "minutes": 30}])
        self.assertEqual(rows, original)

    def test_empty_cancelled_and_public_api(self):
        self.assertEqual(merge_windows([]), [])
        self.assertEqual(merge_windows([{"state": "cancelled", "room": None}]), [])
        self.assertEqual(FORMAT_VERSION, "windows-v1")
        self.assertEqual(label(" A "), "Room  A ")

    def test_invalid_rows(self):
        valid = window(0, 1440)
        bad = [{}, {**valid, "state": "OPEN"}, {**valid, "state": None}]
        for field, values in {"room": ["", " \t", None, 7],
                              "start": [True, 0.0, -1, 1440, None, "0"],
                              "end": [False, 1440.0, 1441, 0, None, "1440"]}.items():
            bad.extend({**valid, field: value} for value in values)
            bad.append({key: value for key, value in valid.items() if key != field})
        for row in bad:
            with self.subTest(row=row), self.assertRaises(ValueError):
                merge_windows([row])
        self.assertEqual(merge_windows([valid])[0]["minutes"], 1440)

    def test_random_windows_against_minute_coverage(self):
        rng = random.Random(17)
        for _ in range(100):
            rows = [window(start, rng.randint(start + 1, 1440))
                    for start in (rng.randrange(1440) for _ in range(30))]
            expected = set().union(*(set(range(row["start"], row["end"])) for row in rows))
            result = merge_windows(rows)[0]
            actual = set().union(*(set(range(start, end)) for start, end in result["windows"]))
            self.assertEqual(actual, expected)
            self.assertEqual(result["minutes"], len(expected))
            self.assertTrue(all(left[1] < right[0]
                                for left, right in zip(result["windows"], result["windows"][1:])))


if __name__ == "__main__":
    unittest.main()
