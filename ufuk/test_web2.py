import random
import unittest
from collections import Counter
from types import SimpleNamespace as Item
from unittest.mock import patch

from .web2 import Web2, Small
from .foodweb import diet


class LayerTests(unittest.TestCase):
    def setUp(self):
        p=self.p=object.__new__(Web2)
        p.small_rng=random.Random(44)
        p.small_serial=2
        p.small_counts=Counter()
        p.small_events=[]
        p.micro=[]
        p.plants=[]
        p.flux=Counter()
        p.width,p.height=300,180
        p.dimensions=(300,180)
        p.box=(300,180,120)
        p.floor=lambda x,y:20.
        p.detritus=[0.]*240
        p.step=150001
        self.b=Small(-1,0,.04,10.,2.,1.,16.,.45,.7)

    def test_wrap_feed_divide_and_conserve(self):
        p,b=self.p,self.b
        b.age=19
        p.micro=[b]
        p.plants=[Item(kind=0,x=299.82,y=10.,z=2.,alive=True)]
        p.update_small()
        self.assertEqual(len(p.micro),2)
        self.assertFalse(p.plants)
        self.assertEqual(p.micro[1].generation,1)
        self.assertGreater(b.x,299)
        self.assertAlmostEqual(sum(u.energy for u in p.micro)+sum(p.detritus)*48,
                               16+36-(.032+.028*b.swim**2+.019*b.sense**2))
        self.assertEqual(len({a.id for a in p.micro}),2)

    def test_small_capture_only_once(self):
        p,b=self.p,self.b
        p.food_distance_sq=lambda a,b:0.
        a=Item(size=1.,fang=.8,chase=.4)
        with patch.object(p,'receive') as receive, patch.object(p.small_rng,'random',return_value=0.):
            self.assertTrue(p.catch_small(a,b))
            self.assertFalse(p.catch_small(a,b))
            receive.assert_called_once_with(a,6,16.,b,'snap',-1,level=2.)
        self.assertEqual(diet(Item(receipts=[0]*6+[8,4])),'microhunter')

    def test_minnow_eats_zooplankton(self):
        fish=Small(-2,1,.1,10.,2.,1.,14.,.45,.7)
        self.p.feed_small(fish,self.b)
        self.assertFalse(self.b.alive)
        self.assertAlmostEqual(fish.energy+sum(self.p.detritus)*48,30.)
        self.assertEqual(self.p.small_counts['minnow_zoo'],1)
