import random
import unittest
from collections import Counter
from types import SimpleNamespace as Item

from .web2 import Web2, Small, CAP
from .web3 import Web3, MATURITY, DIVISION


class SurvivalTests(unittest.TestCase):
    def setUp(self):
        p=self.p=object.__new__(Web3)
        p.small_rng=random.Random(44)
        p.small_serial=2
        p.small_counts=Counter()
        p.small_events=[]
        p.micro=[]
        p.plants=[]
        p.scraps=[]
        p.minerals=[0.]*240
        p.flux=Counter()
        p.width,p.height=300,180
        p.dimensions=(300,180)
        p.box=(300,180,120)
        p.floor=lambda x,y:20.
        p.detritus=[0.]*240
        p.step=150001
        p.stage=1
        self.b=Small(-1,0,.04,10.,2.,1.,18.,.45,.7)

    def test_division_cost_and_age(self):
        p,b=self.p,self.b
        for k in range(4):
            b.kind,b.age,b.energy=k,MATURITY[k],18.
            self.assertFalse(p.can_split(b))
            b.energy=DIVISION[k]
            b.age-=1
            self.assertFalse(p.can_split(b))
            b.age+=1
            self.assertTrue(p.can_split(b))
            self.assertFalse(Web2.can_split(p,b))
            child=p.split_small(b)
            self.assertAlmostEqual(b.energy+child.energy,DIVISION[k])
            self.assertFalse(p.can_split(child))
            self.assertFalse(p.can_split(b))

    def test_no_reseed_or_overflow(self):
        p,b=self.p,self.b
        p.update_small()
        self.assertFalse(p.micro)
        b.age,b.energy=20,24.
        from dataclasses import replace
        p.micro=[replace(b,id=-1-i) for i in range(CAP[0])]
        p.update_small()
        self.assertEqual(len(p.micro),CAP[0])

    def test_refuge_wrap_terrain_and_depth(self):
        import numpy as np
        from .web3 import habitat
        bed=np.full((10,16),2000)
        zone=np.ones_like(bed)
        bed[0,0]=400
        zone[5,8]=3
        original=bed.copy()
        grid=habitat(bed,zone)
        self.assertGreater(grid[9][15],grid[5][1])
        self.assertTrue(np.array_equal(bed,original))
        p,b=self.p,self.b
        p.stage,p.refuges=2,grid
        b.x,b.y=8.,5.
        self.assertEqual(p.shelter(b),0.)
        b.z=19.4
        self.assertAlmostEqual(p.shelter(b),.78)
        from unittest.mock import patch
        p.food_distance_sq=lambda a,b:0.
        with patch.object(p.small_rng,'random',return_value=.1):
            self.assertTrue(p.catch_small(Item(size=1.),b))
        self.assertTrue(b.alive)
        self.assertEqual(p.small_counts['shelter_escape'],1)
        p.micro=[b]
        p.plants=[]
        b.energy=0.
        p.update_small()
        self.assertFalse(p.micro)

    def test_detection_is_conditional(self):
        import math
        p,b=self.p,self.b
        p.stage=3
        p.refuges=[[.8]*300 for _ in range(180)]
        a=Item(sight=8.,twilight=.3,chase=.5,fang=.2)
        p.step=150000
        radius=p.detection(a,b)
        self.assertTrue(0.<radius<8.)
        self.assertTrue(math.isfinite(p.small_score(a,b,.3,radius-.1)[0]))
        self.assertEqual(p.small_score(a,b,.3,radius+.1)[0],-math.inf)
        p.step+=300
        self.assertLess(p.detection(a,b),radius)
        b.z=19.
        self.assertLess(p.detection(a,b),.6*radius)
        fish=Item(x=299.88,y=b.y,z=b.z,kind=1,sense=.5)
        self.assertTrue(p.small_food_visible(fish,b))
        fish.x=3.
        self.assertFalse(p.small_food_visible(fish,b))
        p.stage=2
        self.assertTrue(p.small_food_visible(fish,b))
        self.assertGreater(p.small_score(a,b,.3,7.)[0],0.)

    def test_microbes_depleted_locally_and_no_free_energy(self):
        p,b=self.p,self.b
        p.microbes=[0.]*240
        p.stage=4
        p.filter_microbes(b)
        self.assertEqual(b.energy,18.)
        p.microbes[:2]=[.02,.1]
        p.filter_microbes(b)
        self.assertGreater(b.energy,18.)
        self.assertEqual(p.microbes[1],.1)
        self.assertAlmostEqual(18.+48*.02,b.energy+48*(p.microbes[0]+p.detritus[0]))
        self.assertTrue(0.<p.small_cost(b)<Web2.small_cost(p,b))
        b.energy=.00001
        p.micro=[b]
        p.update_small()
        self.assertFalse(p.micro)
        self.assertEqual(p.small_counts['starved_zooplankton'],1)
        b.energy,b.age=5.,1100
        p.micro=[b]
        p.update_small()
        self.assertFalse(p.micro)
        self.assertEqual(p.small_counts['age_zooplankton'],1)
        self.assertEqual(p.small_counts['lost_zooplankton'],2)

    def test_recent_receipts_only(self):
        from unittest.mock import patch
        a=Item(receipts=[4.]*10)
        with patch.object(Web2,'digest'):
            self.p.stage=3
            self.p.digest(a)
            self.assertEqual(a.receipts,[4.]*10)
            self.p.stage=4
            self.p.digest(a)
            self.assertEqual(a.receipts,[4.]*6+[3.98]*4)


class Compatibility(unittest.TestCase):
    def test_same_founders_and_deterministic_restart(self):
        from contextlib import closing
        from tempfile import TemporaryDirectory
        from .journal import ARCHIVES, Journal, metadata, readonly, restore, sha
        from .world import pack, load
        from .web3 import install
        for label in ('Straits','Reference'):
            with self.subTest(label=label), TemporaryDirectory() as folder:
                v2=ARCHIVES/f'V-Web2-{label}-150000-155000.sqlite'
                with closing(readonly(v2)) as db:
                    source=metadata(db)['source_sha']
                # Confirm that even the random streams match the original fork.
                r=restore(ARCHIVES/f'V-{label}-147000-150000.sqlite',150000)
                p=install(r.w.pools[0])
                rules=p.fork.pop('web3')
                self.assertEqual(sha(pack(r)),source)
                p.fork['web3']=rules
                self.assertEqual(pack(load(pack(r))),pack(r))
                log=Journal(r,directory=folder)
                try:
                    log.advance(r,6)
                finally:
                    log.close()
                self.assertEqual(pack(restore(log.file,150006)),pack(r))
                # The previous archive still replays without the new rules.
                self.assertIs(type(restore(v2,150002).w.pools[0]),Web2)
