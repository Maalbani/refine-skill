from pathlib import Path
import tempfile
import unittest

from make_audit import snapshot


class AuditTests(unittest.TestCase):
    def test_requested_cutoff(self):
        audit, note = snapshot(Path(__file__).parent, "2026-05-12T17:00")
        self.assertEqual(audit["sessions"], [
            {"session": "AM", "confirmed": 2, "waitlisted": 1, "remaining_seats": 1, "fees_due_cents": 3000},
            {"session": "PM", "confirmed": 2, "waitlisted": 0, "remaining_seats": 0, "fees_due_cents": 4000}])
        self.assertEqual(audit["total_fees_due_cents"], 7000)
        self.assertNotIn("| r7 |", note)
        self.assertIn("| r5 |", note)

    def test_waiver_and_history_boundaries(self):
        root = Path(__file__).parent
        before, _ = snapshot(root, "2026-05-12T11:59")
        effective, _ = snapshot(root, "2026-05-12T12:00")
        self.assertEqual(before["total_fees_due_cents"], 13000)
        self.assertEqual(effective["total_fees_due_cents"], 9000)
        at_later_waiver, _ = snapshot(root, "2026-05-13T08:00")
        self.assertEqual(at_later_waiver["sessions"][0]["confirmed"], 2)
        self.assertEqual(at_later_waiver["sessions"][0]["fees_due_cents"], 0)
        after_cancel, _ = snapshot(root, "2026-05-13T09:00")
        self.assertEqual(after_cancel["sessions"][0]["confirmed"], 1)

    def test_overpayment_negative_capacity_and_empty_session(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "sessions.csv").write_text("session,capacity,fee_cents\nA,0,100\nZ,2,50\n")
            (root / "registrations.csv").write_text(
                "registration_id,updated,session,status,paid_cents\nx,2026-01-01T00:00,A,confirmed,150\n")
            audit, _ = snapshot(root, "2026-01-01T00:00")
            self.assertEqual(audit["sessions"][0]["remaining_seats"], -1)
            self.assertEqual(audit["total_fees_due_cents"], 0)
            self.assertEqual(audit["sessions"][1]["confirmed"], 0)
            self.assertEqual(audit["sessions"][1]["remaining_seats"], 2)


if __name__ == "__main__":
    unittest.main()
