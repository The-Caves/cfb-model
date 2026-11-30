"""Regression: finish-line reads immutable grade records locally, without GitHub GETs."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.model_finishline import read_archived_grades


class FinishlineLocalArchiveTests(unittest.TestCase):
    def test_empty_archive_uses_local_checkout_without_api(self):
        from scripts.personnel_forecast_grade import empty_grade_index, INDEX
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/INDEX
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps(empty_grade_index()))
            with patch("scripts.personnel_forecast_grade.store.get_blob_file",
                       side_effect=AssertionError("Unexpected GitHub API read")):
                self.assertEqual(read_archived_grades(root),[])

    def test_missing_index_does_not_silently_fallback_to_api(self):
        with tempfile.TemporaryDirectory() as root:
            with patch("scripts.personnel_forecast_grade.store.get_blob_file",
                       side_effect=AssertionError("Unexpected GitHub API read")):
                self.assertEqual(read_archived_grades(root),[])

    def test_invalid_index_is_rejected(self):
        from scripts.personnel_forecast_grade import INDEX
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/INDEX
            path.parent.mkdir(parents=True)
            path.write_text('{"games":{"x":{"path":"../../bad"}}}')
            with self.assertRaises(ValueError):
                read_archived_grades(root)


if __name__=="__main__":
    unittest.main()
