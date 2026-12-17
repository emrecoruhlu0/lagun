from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import time
import unittest
from .station import Station, journal_row
from .journal import readonly, restore
from .world import pack


class DesktopTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.s = Station(Path(self.temp.name), lengths=(2, 4, 12))

    def tearDown(self):
        s = self.s
        if s.worker:
            s.command(dict(op='stop', id=s.status['id']))
            s.worker.join(60)

    def until(self, predicate):
        with self.s.lock:
            self.assertTrue(self.s.lock.wait_for(lambda: predicate(self.s.status), timeout=75), self.s.status)
            return self.s.status.copy()

    def test_single_owner_observe_pause_stop_resume(self):
        s = self.s
        with ThreadPoolExecutor(2) as pool:
            calls = list(pool.map(s.command, [dict(op='start', steps=12, speed=1)]*2))
        self.assertEqual(sum(bool(c.get('conflict')) for c in calls), 1)
        initial = self.until(lambda x:x['state']=='running' and x['step']>77000)
        key = initial['id']
        s.command(dict(op='pause', id=key))
        time.sleep(.6)
        first = s.command(dict(op='watch', id=key, first=True))
        t = first['run']['step']
        self.assertTrue(json.dumps(first, allow_nan=False))
        self.assertGreater(len(first['picture']['a']), 0)
        with ThreadPoolExecutor(2) as pool:
            for view in pool.map(s.command, [dict(op='watch', id=key, since=t)]*2):
                self.assertNotIn('picture', view)
                self.assertEqual(view['run']['step'], t)
        self.assertTrue(s.command(dict(op='stop', id='old'))['stale'])
        s.command(dict(op='play', id=key))
        self.until(lambda x:x['step']>t)
        s.command(dict(op='stop', id=key))
        final = self.until(lambda x:x['state']=='done')
        file = s.folder/(key+'.sqlite')
        self.assertEqual(journal_row(file)['step'], final['step'])
        self.assertEqual(s.command(dict(op='home'))['recent'][0]['id'], key)
        before = file.read_bytes()
        s.command(dict(op='start', resume=key, steps=2, speed=0))
        end = self.until(lambda x:x['state']=='done')
        self.assertEqual(end['step'], final['step']+2)
        self.assertEqual(file.read_bytes(), before)
        new = s.folder/(end['id']+'.sqlite')
        self.assertEqual(pack(restore(file)), pack(restore(new, final['step'])))
        with readonly(new) as db:
            self.assertEqual(db.execute('select count(*) from steps').fetchone()[0], 3)
        db.close()

    def test_input_and_old_files(self):
        for q in [dict(steps=0), dict(speed=True), dict(preset='missing'), dict(resume='Lag-../../x')]:
            with self.assertRaises(ValueError):
                self.s.command(dict(op='start', **dict({'steps':4}, **q)))
        self.assertEqual(self.s.command({'op':'home'})['recent'], [])
        self.assertEqual(self.s.status['state'], 'idle')
