import unittest
import tempfile
import os
from unittest.mock import patch
from pathlib import Path
from app.main import page, connect

class Starter(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.env=patch.dict(os.environ,{"DB_PATH":str(Path(self.tmp.name)/"workshop.sqlite")})
        self.env.start()
        self.db=connect()

    def tearDown(self):
        self.db.close()
        self.env.stop()
        self.tmp.cleanup()

    def test_immutable_number_and_tag(self):
        with patch.dict(os.environ, {"APP_VERSION":"main-123abcd-1796700000","APP_BUILD_NUMBER":"17","APP_BUILD_ATTEMPT":"2"}):
            body=page(self.db,{})
        self.assertIn("Vegetation Triage",body)
        self.assertIn("Build 17.2",body)
        self.assertIn("main-123abcd-1796700000",body)
