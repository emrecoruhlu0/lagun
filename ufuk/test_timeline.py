"""The offline page keeps every run in its own data file."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest
from .timeline import page, script, write


class DataFiles(unittest.TestCase):
    def test_script_round_trip(self):
        data = dict(cellBytes=1, text='0ab"\\\'$`.')
        body = script('V-Web-1', data)
        self.assertTrue(body.startswith('gecmisVerisi("V-Web-1",') and body.endswith(')\n'))
        self.assertEqual(json.loads('[' + body[len('gecmisVerisi('):-2] + ']'), ['V-Web-1', data])

    def test_unsafe_key(self):
        for key in ('../x', 'a/b', '', 'a b', 'x\n'):
            with self.assertRaises(ValueError):
                script(key, {})

    def test_unchanged_file_is_kept(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.assertTrue(write(folder, 'A', dict(text='x')))
            before = (folder / 'A.js').stat().st_mtime_ns
            self.assertFalse(write(folder, 'A', dict(text='x')))
            self.assertEqual((folder / 'A.js').stat().st_mtime_ns, before)
            self.assertTrue(write(folder, 'A', dict(text='y')))
            self.assertEqual([f.name for f in folder.iterdir()], ['A.js'])

    def test_offline_page_needs_a_folder(self):
        with self.assertRaises(ValueError), TemporaryDirectory() as tmp:
            page(local=Path(tmp))


if __name__ == '__main__':
    unittest.main()
