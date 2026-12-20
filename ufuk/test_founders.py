import json
import unittest
from tempfile import TemporaryDirectory
from contextlib import closing
from .founders import start
from .world import pack,load
from .poses import unpack
from .journal import Journal,readonly,restore


class FounderTests(unittest.TestCase):
    def test_matched_release(self):
        conditions=[]
        for origin in ('fresh','evolved'):
            r=start('Straits',origin)
            p=r.w.pools[0]
            conditions.append(([(a.x,a.y,a.z,a.angle,a.energy,a.age) for a in p.prey],
                json.dumps(p.export_layers()),json.dumps(p.export_web()),p.limit,len(p.plants)))
            self.assertEqual(len(p.prey),20)
            self.assertEqual((r.w.step,p.hunts,p.births[0],p.peak[0],len(p.eggs)),(0,0,0,0,0))
            self.assertTrue(all(a.brain.cell.mode=='regions' for a in p.prey))
            b=pack(r)
            self.assertEqual(b,pack(load(b)))
            with TemporaryDirectory() as work:
                log=Journal(r,directory=work,kind='test')
                log.advance(r,21)
                log.close()
                self.assertEqual(pack(r),pack(restore(log.file)))
                with closing(readonly(log.file)) as db:
                    frames=[unpack(x) for x in db.execute('select * from steps order by t')]
                self.assertEqual([f['m']['t'] for f in frames],list(range(22)))
                self.assertEqual(len(frames[-1]['a']),len(p.prey))
        self.assertEqual(*conditions)
