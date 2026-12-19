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

    def test_stage_validation(self):
        with self.assertRaises(ValueError):
            install(world(),0)
        with self.assertRaises(ValueError):
            install(self.p,1)
