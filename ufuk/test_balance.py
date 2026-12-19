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

    def test_stage_validation(self):
        with self.assertRaises(ValueError):
            install(world(),0)
        with self.assertRaises(ValueError):
            install(self.p,1)
