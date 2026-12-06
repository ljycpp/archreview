"""Regression: Windows-safe launching must keep paths containing spaces intact."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import start


class LaunchTests(unittest.TestCase):
    def test_reads_existing_environment_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / '.env'
            config.write_text('# Local settings\nPORT=8088\nAPI_KEY="test-key"\n', encoding='utf-8')
            self.assertEqual({'PORT': '8088', 'API_KEY': 'test-key'}, start.read_env(config))

    def test_launches_script_under_space_path_and_preserves_exit_code(self):
        with tempfile.TemporaryDirectory(prefix='Arch Review ') as tmp:
            root = Path(tmp)
            (root / 'src').mkdir()
            (root / 'src' / 'app.py').write_text('raise SystemExit(7)', encoding='utf-8')
            with patch.object(start, 'ROOT', root):
                self.assertTrue(callable(getattr(start, 'run_server', None)),
                                'launcher needs a space-safe run_server entry')
                self.assertEqual(7, start.run_server())

if __name__ == '__main__':
    unittest.main()
