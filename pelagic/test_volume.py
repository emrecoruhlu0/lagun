"""Run with python -m unittest pelagic.test_volume."""
import gzip
import json
import hashlib
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path

from agents import Plant
from reef.long_sea import checkpoint
from reef.playback import Run
from .volume import squared, TRAITS
from .branch import lift, freeze, resume, START, MAPS, ARMS, metrics
from .viewer import Lab


class VolumeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.initial = freeze(lift('ridge','niche'))

    def world(self):
        r = resume(self.initial)
        return r,r.w.pools[0]

    def test_lift_all_fields(self):
        total = 0
        eggs = 0
        for key in MAPS:
            for arm in ARMS:
                r = lift(key,arm)
                payload = json.loads(gzip.decompress(freeze(r)))
                src = checkpoint(key,arm,START).read_bytes()
                self.assertEqual(hashlib.sha256(src).hexdigest(),payload['origin']['source'])
                old = json.loads(gzip.decompress(src))
                # Control files predate the optional niches key. Its loader default is False.
                old['config'].setdefault('niches',False)
                new = payload['state']
                old['pools'][0]['track'] = []  # old planar motion cannot be played in 3D
                pool, = new['pools']
                total += len(pool['actors'])
                eggs += len(pool['eggs'])
                for a in pool['actors']+[e[1] for e in pool['eggs']]:
                    self.assertGreater(a['fields'].pop('z'),0)
                    self.assertEqual(a['fields'].pop('vz'),0)
                    for k in TRAITS:
                        self.assertEqual(a['fields'].pop(k),.5)
                self.assertEqual(old,new,key+'-'+arm)
        self.assertEqual((total,eggs),(2365,16))

    def test_resume_deterministic(self):
        r,p = self.world()
        r.advance(6)
        data = freeze(r)
        r.advance(20)
        a = json.loads(gzip.decompress(freeze(r)))
        b = resume(data)
        b.advance(20)
        self.assertEqual(a,json.loads(gzip.decompress(freeze(b))))
        self.assertRaises(ValueError,resume,checkpoint('ridge','niche',START).read_bytes())
        self.assertRaises((KeyError,ValueError),Run.load,data)

    def test_depth_sensory_and_feeding(self):
        r,p = self.world()
        a = p.prey[0]
        p.eggs,p.scraps,p.prey = [],[],[a]
        a.x,a.y,a.z,a.angle,a.gut = 3.,4.,2.,0.,0.
        b = Plant(3.6,4.)
        b.z = 14.
        p.plants = [b]
        p.cache_frame_data()
        self.assertFalse(a.vision.any())
        p.feed([a])
        self.assertTrue(b.alive)
        b.z = 2.4
        p.cache_frame_data()
        self.assertTrue(a.vision.any())
        p.feed([a])
        self.assertFalse(b.alive)
        self.assertGreater(a.gut,0)

    def test_sweep_wraps_only_horizontally(self):
        r,p = self.world()
        a,b = p.prey[:2]
        a.x,a.y,a.z = .5,.5,2.
        b.x,b.y,b.z = 149.5,89.5,28.
        self.assertAlmostEqual(squared(a,b),678.)
        p.start = {a.id:(148.5,88.5,1.)}
        b.z = 1.5
        self.assertAlmostEqual(p.food_distance_sq(a,b),0.)
        self.assertAlmostEqual(p.floor(0,0),p.floor(149.99999999,89.99999999),places=6)

    def test_vertical_isolation_and_hatching(self):
        r,p = self.world()
        a = p.prey[0]
        b = next(b for b in p.prey if a.kin.isdisjoint(b.kin))
        p.prey,p.eggs = [a,b],[]
        d,y,x = max((d,j,i) for j,row in enumerate(p.bed) for i,d in enumerate(row))
        for v in p.prey:
            v.x,v.y,v.age,v.energy,v.spawn_after = x,y,80,240,0
        a.z,b.z = 2.,25.
        p.manage_population()
        self.assertFalse(p.eggs)
        b.z = 4.
        with patch('pelagic.volume.chance',return_value=1.):
            p.manage_population()
        egg, = p.eggs
        self.assertAlmostEqual(egg.child.z,3.)
        self.assertIn('water',r.w.archive[egg.child.id])
        p.step = egg.due
        p.manage_population()
        self.assertIn(egg.child,p.prey)
        self.assertEqual(egg.child.z,3.)

    def test_bounds_and_counts(self):
        r,p = self.world()
        for _ in range(30):
            r.advance(1)
            for a in p.prey+p.plants+p.scraps+[e.child for e in p.eggs]:
                self.assertTrue(0<=a.x<150 and 0<=a.y<90)
                self.assertTrue(0<a.z<p.floor(a.x,a.y))
        m = metrics(r)
        self.assertEqual(m['pop'],p.origin['pop']+m['born']-m['lost'])
        self.assertEqual(m['pop'],sum(m['bins']))
        self.assertTrue(any(abs(a.vz)>.01 for a in p.prey))

    def test_live_reload_and_path_guard(self):
        with TemporaryDirectory() as folder:
            lab = Lab(Path(folder))
            load = dict(action='load',key='atoll',arm='niche',point='start')
            before = lab.command(load)
            lab.command(dict(action='advance',count=3,revision=before['revision']))
            saved = lab.command(dict(action='save',revision=before['revision']))
            self.assertRaises(ValueError,lab.command,dict(load,point='../x'))
            self.assertRaises(ValueError,lab.command,dict(action='advance',revision='x',count=1))
            loaded = lab.command(dict(load,point=saved['saved']))
            self.assertEqual(loaded['frames'][0]['m']['t'],START+3)


if __name__=='__main__':
    unittest.main()
