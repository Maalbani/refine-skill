import unittest

from availability import FORMAT_VERSION, label, merge_windows


def window(start, end, room="A"):
    return dict(state="open", room=room, start=start, end=end)


class AvailabilityTests(unittest.TestCase):
    def test_merge_nested_duplicate_touching_and_disjoint(self):
        rows = [window(20, 30), window(10, 20), window(15, 18),
                window(10, 20), window(50, 60), window(25, 40)]
        self.assertEqual(merge_windows(iter(rows)), [
            dict(room="A", windows=[[10, 40], [50, 60]], minutes=40)])
        self.assertEqual(rows[0], window(20, 30))

    def test_room_trimming_case_and_sorting(self):
        self.assertEqual(merge_windows([window(0, 1, " a "),
                                       window(1, 2, "A"),
                                       window(2, 3, " A ")]), [
            dict(room="A", windows=[[1, 3]], minutes=2),
            dict(room="a", windows=[[0, 1]], minutes=1)])

    def test_cancelled_empty_and_day_boundaries(self):
        self.assertEqual(merge_windows([]), [])
        self.assertEqual(merge_windows([{"state": "cancelled"}]), [])
        self.assertEqual(merge_windows([window(0, 1440)])[0]["minutes"], 1440)

    def test_invalid_open_rows_and_unknown_states(self):
        rows = [{}, {"state": "Open"}, {"state": "open"},
                window(0, 1, " \t"), window(0, 1, None),
                window(True, 2), window(0, False), window(0.0, 2),
                window(0, 2.0), window("0", 2), window(-1, 3),
                window(1, 1), window(3, 2), window(0, 1441)]
        for row in rows:
            with self.subTest(row=row), self.assertRaises(ValueError):
                merge_windows([row])

    def test_public_display_api(self):
        self.assertEqual(FORMAT_VERSION, "windows-v1")
        self.assertEqual(label(" A "), "Room  A ")


if __name__ == "__main__":
    unittest.main()
