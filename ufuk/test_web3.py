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
