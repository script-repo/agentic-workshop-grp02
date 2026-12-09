import tempfile, unittest, os, csv, io
from pathlib import Path
from unittest.mock import patch
from app.main import connect, intake, ranked, export, decide, page, DRAFT, HAZARDS, URGENCIES, extract

class ComprehensiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {"DB_PATH": str(Path(self.tmp.name) / "workshop.sqlite")})
        self.env.start()
        self.db = connect()

    def tearDown(self):
        self.db.close()
        self.env.stop()
        self.tmp.cleanup()

    def test_synthetic_data_validation(self):
        """Test that only synthetic data is accepted"""
        # Valid synthetic data
        valid_csv = "segment,note\nSYN-001,Leaning tree near demo conductor; synthetic observation.\n"
        with self.db:
            count = intake(self.db, valid_csv, "mock")
        self.assertEqual(count, 1)

        # Invalid real data
        invalid_csv = "segment,note\nREAL-001,Real observation\n"
        with self.assertRaises(ValueError), self.db:
            intake(self.db, invalid_csv, "mock")

    def test_hazard_classification(self):
        """Test that hazards are correctly classified"""
        test_cases = [
            ("Leaning tree near demo conductor", "danger tree"),
            ("Close branches in mock corridor", "encroachment"),
            ("Routine brush in demo strip", "brush"),
            ("Unknown object; not enough detail", "unclear")
        ]

        for note_content, expected_hazard in test_cases:
            with self.subTest(note=note_content):
                h, c, u = extract(note_content, "mock")
                self.assertEqual(h, expected_hazard)

    def test_urgency_classification(self):
        """Test that urgencies are correctly classified"""
        test_cases = [
            ("Leaning tree near demo conductor", "urgent"),
            ("Close branches in mock corridor", "review"),
            ("Routine brush in demo strip", "routine"),
            ("Unknown object; not enough detail", "unclear")
        ]

        for note_content, expected_urgency in test_cases:
            with self.subTest(note=note_content):
                h, c, u = extract(note_content, "mock")
                self.assertEqual(u, expected_urgency)

    def test_scoring_algorithm(self):
        """Test that scores are calculated correctly based on urgency and clearance"""
        # Test data with different combinations
        test_cases = [
            # (note, expected_urgency, clearance_concern, expected_score_range)
            ("Leaning tree near demo conductor", "urgent", True, (55, 55)),  # 50 + 5
            ("Close branches in mock corridor", "review", True, (35, 35)),  # 30 + 5
            ("Routine brush in demo strip", "routine", False, (10, 10)),   # 10 + 0
            ("Unknown object; not enough detail", "unclear", False, (20, 20)) # 20 + 0
        ]

        for note_content, expected_urgency, has_concern, expected_range in test_cases:
            with self.subTest(note=note_content):
                h, c, u = extract(note_content, "mock")
                # Mock scoring weights
                weights = {"routine": 10, "unclear": 20, "review": 30, "urgent": 50}
                base_score = weights[u]
                clearance_bonus = 5 if c == "concern" else 0
                expected_score = base_score + clearance_bonus

                # Import the actual weights from the app
                from app.main import WEIGHTS
                actual_base_score = WEIGHTS[u]
                actual_clearance_bonus = 5 if c == "concern" else 0
                actual_expected_score = actual_base_score + actual_clearance_bonus

                # Verify our calculation matches the app logic
                self.assertEqual(u, expected_urgency)
                if has_concern:
                    self.assertEqual(c, "concern")
                self.assertEqual(actual_base_score + actual_clearance_bonus, expected_range[0])

    def test_ranking_order(self):
        """Test that items are properly ranked by score"""
        # Create test data with known scores
        test_csv = """segment,note
SYN-001,Leaning tree near demo conductor; synthetic observation.
SYN-002,Routine brush in demo strip.
SYN-003,Close branches in mock corridor.
"""
        with self.db:
            intake(self.db, test_csv, "mock")

        rows = ranked(self.db)
        # Danger tree (urgent) should rank higher than encroachment (review)
        # which should rank higher than brush (routine)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["hazard"], "danger tree")
        self.assertEqual(rows[0]["urgency"], "urgent")
        self.assertEqual(rows[1]["hazard"], "encroachment")
        self.assertEqual(rows[1]["urgency"], "review")
        self.assertEqual(rows[2]["hazard"], "brush")
        self.assertEqual(rows[2]["urgency"], "routine")

    def test_filtering_functionality(self):
        """Test hazard and urgency filtering"""
        test_csv = """segment,note
SYN-001,Leaning tree near demo conductor; synthetic observation.
SYN-002,Split trunk on dummy patrol grid.
SYN-003,Close branches in mock corridor.
SYN-004,Routine brush in demo strip.
"""
        with self.db:
            intake(self.db, test_csv, "mock")

        # Filter by hazard
        danger_trees = ranked(self.db, hazard="danger tree")
        self.assertEqual(len(danger_trees), 2)  # Both leaning tree and split trunk

        # Filter by urgency
        urgent_items = ranked(self.db, urgency="urgent")
        self.assertEqual(len(urgent_items), 2)

        # Filter by both
        filtered = ranked(self.db, hazard="danger tree", urgency="urgent")
        self.assertEqual(len(filtered), 2)

    def test_human_review_behavior(self):
        """Test the human review and override functionality"""
        test_csv = "segment,note\nSYN-001,Leaning tree near demo conductor; synthetic observation.\n"
        with self.db:
            intake(self.db, test_csv, "mock")

        rows = ranked(self.db)
        self.assertEqual(len(rows), 1)
        ident = rows[0]["id"]

        # Test approval
        with self.db:
            decide(self.db, ident, "approve", "", 0)

        # Check that item appears in export
        exported = export(self.db)
        self.assertIn(DRAFT, exported)
        self.assertIn("SYN-001", exported)

        # Test revocation
        with self.db:
            decide(self.db, ident, "revoke", "", 0)

        # Check that item no longer appears in export
        exported = export(self.db)
        self.assertNotIn(DRAFT, exported)
        self.assertNotIn("SYN-001", exported)

        # Test override ranking
        with self.db:
            decide(self.db, ident, "override", "Safety review needed", 5)

        # Check that override reason is stored
        rows = ranked(self.db)
        self.assertEqual(rows[0]["override_reason"], "Safety review needed")
        self.assertEqual(rows[0]["rank_override"], 5)

    def test_audit_logging(self):
        """Test that all decisions are properly audited"""
        test_csv = "segment,note\nSYN-001,Leaning tree near demo conductor; synthetic observation.\n"
        with self.db:
            intake(self.db, test_csv, "mock")

        rows = ranked(self.db)
        ident = rows[0]["id"]

        # Make a decision
        with self.db:
            decide(self.db, ident, "approve", "Reviewed and approved", 0)

        # Check audit log
        audit_rows = self.db.execute("SELECT action, reason FROM audit").fetchall()
        self.assertEqual(len(audit_rows), 1)
        self.assertEqual(audit_rows[0]["action"], "approve")
        self.assertEqual(audit_rows[0]["reason"], "Reviewed and approved")

    def test_output_handling_security(self):
        """Test that output properly escapes HTML content"""
        # Test with content that gets classified
        malicious_note = 'Tree leans with <script>alert("xss")</script> in description.'
        malicious_csv = f'segment,note\nSYN-001,{malicious_note}\n'
        with self.db:
            intake(self.db, malicious_csv, "mock")

        # Check that HTML is escaped in the page output
        page_content = page(self.db, {})
        # The note content itself is not directly displayed in the table
        # But let's verify that dangerous content in override reasons is escaped
        rows = ranked(self.db)
        ident = rows[0]["id"]

        # Add an override with HTML content
        with self.db:
            decide(self.db, ident, "override", 'Override reason with <script>alert("xss")</script>', 1)

        # Check that HTML is escaped in the override reason display
        page_content = page(self.db, {})
        self.assertIn("&lt;script&gt;", page_content)
        self.assertNotIn("<script>", page_content)

    def test_all_hazards_and_urgencies_covered(self):
        """Test that all defined hazards and urgencies are properly handled"""
        # Check that all HAZARDS are defined constants
        self.assertIn("danger tree", HAZARDS)
        self.assertIn("encroachment", HAZARDS)
        self.assertIn("brush", HAZARDS)
        self.assertIn("unclear", HAZARDS)

        # Check that all URGENCIES are defined constants
        self.assertIn("urgent", URGENCIES)
        self.assertIn("review", URGENCIES)
        self.assertIn("routine", URGENCIES)
        self.assertIn("unclear", URGENCIES)

    def test_boundary_conditions(self):
        """Test boundary conditions and edge cases"""
        # Test minimum and maximum note lengths
        min_length_csv = "segment,note\nSYN-001,A\n"  # 1 character
        max_length_csv = "segment,note\nSYN-001," + "A" * 600 + "\n"  # 600 characters

        with self.db:
            count1 = intake(self.db, min_length_csv, "mock")
            count2 = intake(self.db, max_length_csv, "mock")

        self.assertEqual(count1, 1)
        self.assertEqual(count2, 1)

        # Test note too long
        too_long_csv = "segment,note\nSYN-001," + "A" * 601 + "\n"  # 601 characters
        with self.assertRaises(ValueError), self.db:
            intake(self.db, too_long_csv, "mock")

    def test_rank_override_functionality(self):
        """Test the rank override functionality in detail"""
        # Create multiple items
        test_csv = """segment,note
SYN-001,Leaning tree near demo conductor; synthetic observation.
SYN-002,Routine brush in demo strip.
SYN-003,Close branches in mock corridor.
"""
        with self.db:
            intake(self.db, test_csv, "mock")

        rows = ranked(self.db)
        routine_item_id = rows[1]["id"]  # Should be the routine brush item

        # Override the routine item to rank first
        with self.db:
            decide(self.db, routine_item_id, "override", "Immediate attention needed", 1)

        # Check that it now ranks first
        new_rows = ranked(self.db)
        self.assertEqual(new_rows[0]["id"], routine_item_id)
        self.assertEqual(new_rows[0]["rank_override"], 1)
        self.assertEqual(new_rows[0]["override_reason"], "Immediate attention needed")

if __name__ == "__main__":
    unittest.main()