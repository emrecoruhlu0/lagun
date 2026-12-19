import json
import unittest
from .journal import ARCHIVES
from .scope import Scope
from .station import Station, journal_row


class ScopeTests(unittest.TestCase):
    def setUp(self):
        self.file=ARCHIVES/'V-Bal4-Straits-160000-162000.sqlite'
        self.scope=Scope()

    def test_window_and_packet(self):
        first=self.scope.read(self.file,500,160000)
        self.assertEqual(first['events'],[])
        self.assertEqual(first['births'],0)
        self.assertEqual(sum(first['meals']),0)
        r=self.scope.read(self.file,2000)
        self.assertEqual(len(r['chart']),2001)
        self.assertEqual(sum(g[0] for g in r['groups'][:2]),len(r['animals']))
        self.assertEqual(sum(g[0] for g in r['groups'][2:]),len(r['animals']))
        self.assertEqual(sum(r['kills']),len({e[3] for e in r['events'] if e[1] in ('ambush','pursuit','pack')}))
        for start,end,born,eaten,other,age,starved,lost,crowded in r['causes']:
            self.assertEqual(start+born,end+eaten+other+lost)
            self.assertEqual(age+starved,lost)
        self.assertEqual(r['iso']['step'],162000)
        self.assertEqual(sum(r['web']['small']['pop']),r['chart'][-1][7])
        json.dumps(r,allow_nan=False)
        self.assertEqual(self.scope.read(self.file,100,160107),Scope().read(self.file,100,160107))

    def test_snapshot_uses_real_neural_state(self):
        import random
        from .scope import read_specimen
        seed=random.getstate()
        item=read_specimen(self.file,162000,42882)
        self.assertEqual(item['fields']['id'],42882)
        self.assertEqual(item['brain']['spikes'],3)
        self.assertEqual(len(item['brain']['ids']),154)
        small=read_specimen(self.file,162000,item['index'][-1][0])
        self.assertEqual(len(small['guard']),3)
        self.assertLess(small['id'],0)
        self.assertEqual(random.getstate(),seed)
        self.assertEqual(read_specimen(self.file,160010,None)['t'],160000)

    def test_routes(self):
        s=Station()
        self.assertIn(self.file.stem,s.command(dict(op='scope_runs')))
        item=journal_row(self.file,True)
        self.assertEqual(item['web']['balance']['stage'],4)
        self.assertEqual(sum(item['web']['census']['eco']),item['pop'])
        for q in [dict(id='../../hello',archive=True),dict(id=self.file.stem),
                  dict(id=self.file.stem,span=99999,archive=True),
                  dict(id=self.file.stem,at=500,archive=True)]:
            with self.assertRaises(ValueError):
                s.command(dict(op='scope',**q))

    def test_original_does_not_require_balance(self):
        r=self.scope.read(ARCHIVES/'V-Web3-Reference-155000-160000.sqlite',100,155050)
        self.assertEqual(r['lo'],155000)
        self.assertEqual(len(r['causes']),4)
        self.assertNotIn('balance',r['web'])
