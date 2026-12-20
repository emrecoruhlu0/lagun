from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import time
import unittest
from .station import Station, journal_row
from .journal import Journal, readonly, restore
from .world import pack


# Every preset restores a long archive. The presets are split into PARTS classes so
# run_tests.py can check them in parallel processes. Together they cover all presets.
PARTS = 4


class Desktop(unittest.TestCase):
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


class DesktopTests(Desktop):
    def test_presets_are_split_completely(self):
        keys = list(self.s.presets)
        parts = [keys[i::PARTS] for i in range(PARTS)]
        self.assertEqual(sorted(sum(parts, [])), sorted(keys))
        self.assertEqual(len(set(sum(parts, []))), len(keys))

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

    def test_other_journal_requires_live_progress(self):
        s = self.s
        from .world import load, path
        r = load(path('F2', 66000).read_bytes())
        source = Journal(r, directory=s.folder)
        key = source.file.stem
        try:
            self.assertFalse(s.sources()['other'])
            source.advance(r, 1)
            self.assertEqual(s.sources()['other'][0]['id'], key)
            snapshot = s.command(dict(op='other', id=key))
            self.assertEqual(snapshot['step'], 66001)
            self.assertEqual(len(snapshot['positions']), snapshot['pop'])
        finally:
            source.close()
        self.assertFalse(s.sources()['other'])
        self.assertEqual(s.command(dict(op='other', id=key))['state'], 'closed')

    def test_input_and_old_files(self):
        for q in [dict(steps=0), dict(speed=True), dict(preset='missing'), dict(resume='Lag-../../x')]:
            with self.assertRaises(ValueError):
                self.s.command(dict(op='start', **dict({'steps':4}, **q)))
        self.assertEqual(self.s.command({'op':'home'})['recent'], [])
        self.assertEqual(self.s.status['state'], 'idle')


class Presets(Desktop):
    def check_presets(self, part):
        s = self.s
        for key, (_, arm, step, _) in list(s.presets.items())[part::PARTS]:
            with self.subTest(preset=key):
                s.command(dict(op='start', preset=key, steps=2, speed=0))
                run = self.until(lambda x:x['state'] in ('done','error','extinct'))
                self.assertEqual(run['state'], 'done')
                self.assertEqual(run['step'], step+2)
                self.assertEqual(journal_row(s.folder/(run['id']+'.sqlite'))['arm'], arm)
                self.assertTrue(json.dumps(s.picture, allow_nan=False))
                if key.startswith(('straits','reference')):
                    from .station import observer_terrain
                    file=s.folder/(run['id']+'.sqlite')
                    terrain=observer_terrain(file)
                    self.assertEqual(s.terrain,terrain)
                    self.assertEqual(terrain['atlas']['name'],'Boğazlar Denizi' if key.startswith('straits') else 'Ufuk Denizi')
                    self.assertTrue(journal_row(file,True)['chart'])
                    self.assertNotIn('chart',journal_row(file,True,step))
                if key.startswith(('web','straits','reference')):
                    self.assertEqual(s.picture['m']['web']['start'],77000)
                    if any(tag in key for tag in ('-web2','-web3','-race','-room','-balance')):
                        w=s.picture['m']['web']
                        self.assertEqual(sum(w['small']['pop']),len(s.picture['micro']))
                        self.assertEqual(len(w['nutrition']),3)
                        self.assertEqual(len(w['meals']),10)
                        self.assertEqual('sheltered' in w['small'],'-web2' not in key)
                        self.assertEqual('guard' in w,'-race' in key or '-balance' in key)
                        if '-balance' in key:
                            self.assertEqual(w['balance']['stage'],4)
                        if '-race' in key or '-room' in key:
                            self.assertEqual(w['room'],[1024,3072])
                        self.assertEqual(journal_row(file,True)['web']['small']['pop'],w['small']['pop'])
                        # Embryos only expose generation and form. The diet
                        # and nutrient panel is bound to hatched individuals.
                        live={a[0] for a in s.picture['a']}
                        eggs={e[0] for e in s.picture['e']}
                        meta=s.picture['meta']
                        self.assertTrue(live.isdisjoint(eggs))
                        self.assertEqual(live|eggs,set(meta))
                        self.assertEqual(len(live),run['pop'])
                        self.assertTrue(all(len(meta[i])==2 for i in eggs))
                        for i in live:
                            self.assertEqual(len(meta[i][10]),3)
                            self.assertTrue(all(0<=n<=100 for n in meta[i][10]))
                    if key=='web-late':
                        self.assertGreaterEqual(sum(s.picture['m']['web']['tactics']),240)
                    self.assertEqual(len(s.picture['minerals']),240)
                    self.assertEqual(sum(s.picture['m']['web']['diets']),run['pop'])
                    self.assertEqual(len(s.picture['meta'][s.picture['a'][0][0]][5]),9)
                else:
                    self.assertNotIn('web',s.picture['m'])


class Presets0(Presets):
    def test_desktop_presets(self):
        self.check_presets(0)


class Presets1(Presets):
    def test_desktop_presets(self):
        self.check_presets(1)


class Presets2(Presets):
    def test_desktop_presets(self):
        self.check_presets(2)


class Presets3(Presets):
    def test_desktop_presets(self):
        self.check_presets(3)
