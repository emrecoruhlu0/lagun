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

    def test_freeze_live(self):
        from .freeze_run import publish
        r=load(self.raw)
        j=Journal(r,directory=self.folder)
        self.addCleanup(j.db.close)
        j.advance(r,2,probe=True)
        args=(j.file.stem,self.folder,self.folder/'history')
        with self.assertRaises(ValueError):
            publish(*args)
        j.close()
        copy=publish(*args)
        self.assertTrue(j.file.exists())
        self.assertEqual(pack(restore(copy)),pack(r))
        with self.assertRaises(FileExistsError):
            publish(*args)

    def test_separate_batch(self):
        from .trials import simulate
        from .audit import inspect
        output=self.folder/'series'
        for arm,first in [('A',54000),('V',66000)]:
            raw=path(arm,first).read_bytes()
            file=simulate((arm,first,first+2),journals=self.folder,output=output)
            self.assertEqual(path(arm,first).read_bytes(),raw)
            self.assertEqual(inspect(file,True)['steps'],2)
            self.assertEqual(pack(restore(file)),(output/file.stem/path(arm,first+2).name).read_bytes())
            self.assertTrue((output/file.stem/(arm+'.view.gz')).is_file())

    def test_replay_waits_for_first_commit(self):
        from unittest.mock import patch
        from .freeze_run import wait_for_initial_commit
        file=self.folder/'opening.sqlite'
        with closing(sqlite3.connect(file)) as writer:
            with self.assertRaises(TimeoutError):
                wait_for_initial_commit(file,timeout=0)
            writer.execute('CREATE TABLE meta(key TEXT PRIMARY KEY,value TEXT)')
            writer.execute("INSERT INTO meta VALUES('start','160000')")
            # Table creation is visible, but the transaction is not.
            with patch('ufuk.freeze_run.sleep',side_effect=lambda _:writer.commit()) as pause:
                self.assertEqual(wait_for_initial_commit(file),{'start':160000})
                pause.assert_called_once()

    def test_parallel_freeze_rejects_changes(self):
        from .freeze_run import publish,replay_ahead,verify_copy
        f=continue_run(load(self.raw),3,directory=self.folder,name='short')
        dst=publish('short',self.folder,self.folder/'closed',until=66003)
        proof=replay_ahead(f,66003)
        with closing(sqlite3.connect(f)) as db:
            db.execute('update steps set energy=energy+1 where t=66002')
            db.commit()
        with self.assertRaisesRegex(ValueError,'66002'):
            verify_copy(f,proof)
        verify_copy(dst,proof)
