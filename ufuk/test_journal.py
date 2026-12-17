import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from .journal import Journal,metadata,readonly,restore,positions
from .experiment import continue_run
from .world import load,pack,path


class Replay(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.folder=Path(tmp.name)
        self.addCleanup(tmp.cleanup)
        self.raw=path('A',66000).read_bytes()

    def test_no_gap_and_integrity(self):
        r=load(self.raw)
        j=Journal(r,directory=self.folder,source=self.raw)
        self.addCleanup(j.db.close)
        with self.assertRaises(ValueError):
            j.record(r)
        j.advance(r,3,probe=True)
        ref=pack(r)
        j.advance(r,2)
        j.close()
        with closing(readonly(j.file)) as db:
            info=metadata(db)
            self.assertEqual(info['limit'],506)
            self.assertEqual(db.execute('select count(*) from steps').fetchone()[0],6)
            for n,blob in db.execute('select pop,positions from steps'):
                self.assertEqual(n,len(positions(blob)))
        self.assertEqual(pack(restore(j.file,66003)),ref)
        with self.assertRaises(ValueError):
            restore(j.file,66006)
        with closing(sqlite3.connect(j.file)) as db:
            db.execute('update steps set digest=? where t=66002',(bytes(32),))
            db.commit()
        with self.assertRaisesRegex(ValueError,'66002'):
            restore(j.file,66003)

    def test_custom_limit_and_replay(self):
        r=load(self.raw)
        f=continue_run(r,4,limit=1024,directory=self.folder,name='branch')
        self.assertEqual(restore(f,66001).w.pools[0].limit,1024)
        restored=restore(f)
        self.assertEqual(restored.w.step,66004)
        self.assertEqual(pack(restored),pack(r))
        with self.assertRaises(FileExistsError):
            continue_run(r,4,directory=self.folder,name='branch')
