import tempfile, unittest, os
from pathlib import Path
from unittest.mock import patch
from app.main import connect, intake, ranked, export, decide, page

class WorstCaseDataTests(unittest.TestCase):
    """Tests for handling worst-case synthetic data scenarios"""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {"DB_PATH": str(Path(self.tmp.name) / "workshop.sqlite")})
        self.env.start()
        self.db = connect()

    def tearDown(self):
        self.db.close()
        self.env.stop()
        self.tmp.cleanup()

    def test_extreme_lengths_and_unicode(self):
        """Test handling of extreme text lengths and Unicode characters"""
        # Test with very long note (but within limits)
        long_note = "A" * 600  # Maximum allowed length
        csv_data = f"segment,note\nSYN-001,{long_note}\n"

        with self.db:
            count = intake(self.db, csv_data, "mock")
        self.assertEqual(count, 1)

        # Test with Unicode characters
        unicode_note = "Tree with ñáçé unicode characters and emoji 🌳🌲🌴"
        csv_data = f"segment,note\nSYN-002,{unicode_note}\n"

        with self.db:
            count = intake(self.db, csv_data, "mock")
        self.assertEqual(count, 1)

    def test_special_characters_and_injection_attempts(self):
        """Test handling of special characters and potential injection attempts"""
        # Test SQL injection attempt in note content
        sql_injection = "'; DROP TABLE notes; --"
        csv_data = f"segment,note\nSYN-001,Note containing {sql_injection}\n"

        with self.db:
            count = intake(self.db, csv_data, "mock")
        self.assertEqual(count, 1)

        # Verify the data was stored safely
        rows = ranked(self.db)
        self.assertEqual(len(rows), 1)

        # Test with override reason containing special characters
        ident = rows[0]["id"]
        special_reason = 'Special chars: \'&"<>&[]{}@#$%^*()'
        with self.db:
            decide(self.db, ident, "override", special_reason, 1)

        # Verify proper escaping in output
        page_content = page(self.db, {})
        # Check that at least some of the content is present (properly escaped)
        self.assertIn("Special chars:", page_content)
        # Check that HTML entities are used for special characters that need escaping
        self.assertIn("&lt;", page_content)    # Escaped less than
        self.assertIn("&amp;", page_content)   # Escaped ampersand
        self.assertIn("&gt;", page_content)    # Escaped greater than
        self.assertNotIn("<script>", page_content)  # Malicious content should not appear

    def test_boundary_segment_numbers(self):
        """Test boundary conditions for segment numbering"""
        # Test various SYN-### formats
        test_segments = [
            "SYN-000",  # Minimum number
            "SYN-001",  # Common format
            "SYN-099",  # Mid-range
            "SYN-999",  # Maximum valid number
        ]

        for i, segment in enumerate(test_segments):
            csv_data = f"segment,note\n{segment},Test note for {segment}.\n"
            with self.db:
                count = intake(self.db, csv_data, "mock")
            self.assertEqual(count, 1, f"Failed for segment {segment}")

            # Clear the database for next test
            if i < len(test_segments) - 1:
                self.db.execute("DELETE FROM notes")
                self.db.commit()

    def test_empty_and_edge_case_fields(self):
        """Test handling of empty and edge case field values"""
        # Test with minimal valid content
        minimal_csv = "segment,note\nSYN-001,A\n"  # Single character note
        with self.db:
            count = intake(self.db, minimal_csv, "mock")
        self.assertEqual(count, 1)

    def test_multiple_ranks_and_approvals(self):
        """Test handling of multiple rank overrides and approvals"""
        # Create multiple items
        csv_data = """segment,note
SYN-001,Leaning tree near demo conductor; synthetic observation.
SYN-002,Close branches in mock corridor.
SYN-003,Routine brush in demo strip.
"""
        with self.db:
            intake(self.db, csv_data, "mock")

        rows = ranked(self.db)
        self.assertEqual(len(rows), 3)

        # Test that we can override the rank of an item
        # Let's move the last item (routine brush) to position 1
        with self.db:
            decide(self.db, rows[2]["id"], "override", "Moved to top", 1)

        # Verify that the override was applied
        new_rows = ranked(self.db)
        # The overridden item should now be at the position specified (1-indexed)
        overridden_item = next((r for r in new_rows if r["id"] == rows[2]["id"]), None)
        self.assertIsNotNone(overridden_item)
        # Check that it has the override values
        self.assertEqual(overridden_item["rank_override"], 1)
        self.assertEqual(overridden_item["override_reason"], "Moved to top")

        # Test approving an item
        with self.db:
            decide(self.db, new_rows[0]["id"], "approve", "", 0)

        # Verify export contains the approved item
        exported = export(self.db)
        self.assertIn("DRAFT:", exported)  # Draft marker should be present
        self.assertIn("SYN-003", exported)  # The approved item should be in export

        # Test revoking approval
        with self.db:
            decide(self.db, new_rows[0]["id"], "revoke", "", 0)

        # Verify export no longer contains the item
        exported = export(self.db)
        self.assertNotIn("SYN-003", exported)

if __name__ == "__main__":
    unittest.main()