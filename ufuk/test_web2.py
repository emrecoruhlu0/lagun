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
        p.scraps=[]
        p.minerals=[0.]*240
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

    def test_decomposition_debits_patch_and_scavenging_cannot_duplicate(self):
        p,b=self.p,self.b
        b.kind=3
        b.z=19.3
        p.detritus[0]=.002
        p.break_down(b,None)
        self.assertEqual(p.detritus[0],0.)
        self.assertAlmostEqual(b.energy+48*p.minerals[0],16+.002*48)
        b.kind=2
        scrap=Item(amount=10.,x=b.x,y=b.y,z=b.z)
        initial=b.energy
        p.break_down(b,scrap)
        self.assertAlmostEqual(b.energy-initial+48*p.detritus[0],10.)
        self.assertEqual(scrap.amount,0.)
        p.break_down(b,scrap)
        self.assertEqual(p.small_counts['scavenged'],1)

    def test_new_size_range_is_opt_in(self):
        from dataclasses import replace
        from reef.model import Bays, Experiment
        from reef.inheritance import offspring
        w=Bays(Experiment(seed=123,contact=2000),archive=True)
        p=w.pools[0]
        a,b=p.prey[:2]
        for size,legacy in ((.49,.65),(2.1,1.55)):
            for parent in (a,b):
                parent.genes=replace(parent.genes,size=size)
            with patch('reef.inheritance.random.random',return_value=.99):
                args=(a,b,w.new_id(),0,0,True,p.settings)
                self.assertEqual(offspring(*args).genes.size,legacy)
                self.assertEqual(offspring(*args,size_rule=Web2.size_rule).genes.size,size)

    def test_deficiency_changes_cost_and_preference(self):
        from .web2 import assimilate, maintenance
        a=Item(size=1.,energy=20.,nutrition=[0.,.9,.9])
        self.assertGreater(self.p.appetite(a,5),self.p.appetite(a,0))
        maintenance(a)
        self.assertLess(a.energy,20.)
        old=a.energy
        assimilate(a,5,900.)
        self.assertEqual(a.nutrition,[1.]*3)
        maintenance(a)
        self.assertEqual(a.energy,old)

    def test_digestive_tradeoff(self):
        a=Item(genes=Item(meat=.5),sieve=.45,form=2,jaw=.5,eco=.5,
               protease=.5,fang=.5,raid=.5,gland=0.)
        plant=[self.p.yield_fraction(a,k) for k in range(len(self.p.foods))]
        a.gland=1.
        animal=[self.p.yield_fraction(a,k) for k in range(len(self.p.foods))]
        self.assertTrue(all(0<min(x,y)<max(x,y)<1 and (x>y)==(k<3)
                            for k,(x,y) in enumerate(zip(plant,animal))))

    def test_no_drive_cliff(self):
        from .foodweb import FoodWeb
        a=Item(size=1.,team=.3)
        b=Item(size=1.3,alert=.65)
        self.assertEqual(FoodWeb.hunt_value(self.p,a,b,.52),float('-inf'))
        with patch.object(self.p.small_rng,'random',return_value=.5):
            scores=[self.p.hunt_value(a,b,d) for d in (.05,.529,.531,.95)]
            self.assertTrue(0<scores[0]<scores[1]<scores[2]<scores[3])
            self.assertLess(scores[2]-scores[1],.002)
        with patch.object(self.p.small_rng,'random',return_value=.9999):
            self.assertGreater(self.p.hunt_value(a,b,.05),.7)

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
