import os
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch
import app

class ConfigTests(unittest.TestCase):
    def test_persist_and_secret_boundary(self):
        path=app.ROOT/'data'/('config-test-'+uuid.uuid4().hex+'.env')
        with patch.dict(os.environ,{'ARCHREVIEW_CONFIG':str(path),'API_BASE_URL':'https://example.com/v1','API_KEY':'test-private','PLANNER_MODEL':'p','DETECTOR_MODEL':'a','ADVISOR_MODEL':'b'}):
            result=app.update_config({'PLANNER_MODEL':'new-p','API_KEY':''})
            self.assertTrue(result['configured'])
            self.assertNotIn('test-private',str(result))
            self.assertEqual('new-p',result['models']['PLANNER'])
            self.assertIn('API_KEY=test-private',path.read_text())
            os.environ['PLANNER_MODEL']='stale'
            app.load_env()
            self.assertEqual('new-p',os.environ['PLANNER_MODEL'])
            for invalid in ('http://example.com/v1','https://user:secret@example.com/v1','https://example.com/v1?key=secret'):
                with self.assertRaises(ValueError):app.update_config({'API_BASE_URL':invalid})
            with self.assertRaises(ValueError):app.update_config({'API_KEY':'bad'+chr(10)+'value'})
            self.assertFalse(app.update_config({'clear_key':True})['configured'])
