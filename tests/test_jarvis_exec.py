import json
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import jarvis_exec as tracker


class ExecutiveTrackerTests(unittest.TestCase):
    def test_project_task_persistence_and_completion(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "state.json"
            data = tracker.load_store(path)
            project = tracker.add_project(data, "OpenGym AI", "Workout tracking", "active")
            task = tracker.add_task(data, "Build workout logging", project["id"], "2026-12-20")
            tracker.save_store(data, path)
            restored = tracker.load_store(path)
            self.assertEqual(restored["projects"][0]["name"], "OpenGym AI")
            tracker.complete_task(restored, task["id"])
            tracker.save_store(restored, path)
            self.assertEqual(tracker.load_store(path)["tasks"][0]["status"], "done")

    def test_reject_duplicate_project_and_unknown_project(self):
        data = tracker.blank_store()
        tracker.add_project(data, "Jarvis")
        with self.assertRaises(ValueError):
            tracker.add_project(data, "jarvis")
        with self.assertRaises(ValueError):
            tracker.add_task(data, "Bad task", "missing-project")

    def test_dashboard_shows_open_task_and_overdue_count(self):
        data = tracker.blank_store()
        tracker.add_project(data, "Mahoraga", status="active")
        tracker.add_task(data, "Weekly review", due="2000-01-01")
        report = tracker.dashboard(data)
        self.assertIn("Weekly review", report)
        self.assertIn("Overdue: 1", report)


if __name__ == "__main__":
    unittest.main()
