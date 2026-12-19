import unittest
from unittest.mock import patch
from types import SimpleNamespace as Item
from .test_ecology import world
from .balance import install


class BalanceTests(unittest.TestCase):
    def setUp(self):
        self.p=install(world(),1)
        self.p.small_serial=1
        self.p.small_events=[]
        self.p.shelter=lambda b:.6

    def test_nurseries(self):
        p=self.p
        b=p.micro[0]
        b.age,b.energy=6,19.
        self.assertTrue(p.can_split(b))
        with patch.object(p.small_rng,'random',return_value=.5):
            self.assertTrue(p.has_space(b,[1]*4))
            self.assertFalse(p.has_space(b,[700]*4))
        self.assertEqual(b.energy,19.)
        with patch.object(p.small_rng,'random',return_value=0.):
            self.assertTrue(p.has_space(b,[700]*4))
        child=p.split_small(b)
        self.assertEqual(child.energy+b.energy,19.)

    def test_escape_from_minnow(self):
        p=self.p
        b=p.micro[0]
        with patch.object(p.small_rng,'random',return_value=0.):
            p.feed_small(Item(kind=1,swim=.3),b)
        self.assertTrue(b.alive)
        self.assertEqual(p.small_counts['dodge_minnow'],1)

    def test_hungry_hunter_switches(self):
        from .defense import Contest
        p=install(world(),2)
        p.fallback={}
        p.plants=[Item(kind=1,x=0.,y=0.,z=1.)]
        p.plant_index=Item(query_ball_point=lambda *args,**kw:[0])
        p.dimensions=(300,180)
        p.yield_fraction=lambda a,k:.75
        a=Item(id=5,x=1.,y=1.,z=1.,energy=48.,sight=8.,size=1.,sieve=.2,
               gut=1.,receipts=[0.]*5+[50.]+[0.]*4)
        with patch.object(Contest,'plan',return_value=None):
            self.assertEqual(p.plan(a,[],[]),('forage',p.plants[0]))
            self.assertEqual(p.fallback[5],5)
            a.energy=200.
            self.assertIsNone(p.plan(a,[],[]))
        a.energy=40.
        with patch.object(Contest,'plan',return_value=('pursuit',a)):
            self.assertEqual(p.plan(a,[],[])[0],'pursuit')

    def test_school_wrap_and_recruit(self):
        p=install(world(),3)
        p.box=(300,180,120)
        p.dimensions=(300,180)
        p.small_events=[]
        a=p.micro[0]
        from copy import copy
        b=copy(a)
        b.id=-2
        b.x=299.8
        b.angle=1.2
        p.micro.append(b)
        p.school_small()
        self.assertEqual(p.small_counts['school_turns'],2)
        def adult(i,x):
            return Item(id=i,x=x,y=2.,z=1.,energy=100.,age=1000,kin={i},gut=3.,
                        size=1.,sight=7.,team=1.,rest_until=0,chase=.4)
        l,t,h=adult(1,.2),adult(2,299.8),adult(3,299.5)
        p.prey=[l,t,h]
        p.plans={1:('pursuit',t)}
        p.signal=lambda *args:None
        p.coordinate()
        self.assertEqual(p.plans[3],('pursuit',t))
        self.assertEqual(p.small_events,[['join',1,3,2]])
        del p.plans[3]
        h.kin.add(2)
        p.coordinate()
        self.assertNotIn(3,p.plans)

    def test_ridge_is_not_mate_rejection(self):
        from pelagic.volume import encounters
        p=install(world(),4)
        p.width,p.height=300,180
        p.dimensions=(300,180)
        p.atlas=Item(targets=[.1,.8])
        p.habitat=lambda a:0
        p.floor=lambda x,y:2. if x<.2 else 13.
        a=Item(x=299.,y=2.,z=5.,kin={1})
        b=Item(x=1.,y=2.,z=5.,kin={2})
        self.assertEqual(list(encounters([a,b],5,p.dimensions,p.breeding_access)),[])
        self.assertEqual(p.small_counts['ridge'],1)
        self.assertEqual(len(list(encounters([a,b],5,p.dimensions))),1)
        p.floor=lambda x,y:13.
        self.assertTrue(p.breeding_access(a,b))
        self.assertEqual(p.small_counts['accessible'],1)

    def test_pilot_and_segments(self):
        from .marathon import balance_gate,run_name
        self.assertTrue(balance_gate(25,60,[1]*4,[1]*4))
        for low,last,counts,born in [(24,60,[2]*4,[1]*4),(27,59,[2]*4,[1]*4),
                                     (28,62,[1,0,1,2],[1]*4),(30,90,[3]*4,[0,1,1,1])]:
            self.assertFalse(balance_gate(low,last,counts,born))
        self.assertEqual(run_name('Reference',198000),'V-Bal4-Reference-198000-200000')
        for lo in (159999,160012,200000):
            with self.assertRaises(ValueError):
                run_name('Straits',lo)

    def test_stage_validation(self):
        with self.assertRaises(ValueError):
            install(world(),0)
        with self.assertRaises(ValueError):
            install(self.p,1)
