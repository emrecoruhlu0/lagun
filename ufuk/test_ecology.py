import random
from collections import Counter
from types import SimpleNamespace as Item
import unittest
from .ecology import install, OpenWeb, START, MAIN, MOBILE
from .web3 import Web3, STAGES
from .web2 import CAP, Small


def world():
    p=object.__new__(Web3)
    p.fork={}
    p.stage=len(STAGES)
    p.limit=506
    p.step=START
    p.small_counts=Counter()
    p.small_rng=random.Random(8)
    p.web_rng=random.Random(9)
    p.micro=[Small(-1,0,.2,10.,1.,0.,28.,.6,.8,2,30)]
    p.prey=[]
    p.eggs=[]
    return p


class Capacity(unittest.TestCase):
    def test_old_and_shared_budget(self):
        p=world()
        b=p.micro[0]
        old=p.small_rng.getstate()
        self.assertFalse(p.has_space(b,CAP))
        install(p,'room')
        self.assertIsInstance(p,OpenWeb)
        self.assertTrue(p.has_space(b,CAP))
        self.assertEqual(p.limit,MAIN)
        self.assertEqual(p.small_rng.getstate(),old)
        self.assertIs(b,p.micro[0])
        p.micro*=MOBILE
        self.assertFalse(p.has_space(b,[0]*4))
        self.assertEqual(p.small_counts['blocked'],1)
        with self.assertRaises(ValueError):
            install(p,'room')

    def test_paired_streams(self):
        p=install(world(),'control')
        self.assertEqual(p.fork,{})
        a,b=[install(world(),mode,future=160019) for mode in ('room','control')]
        self.assertEqual(a.small_rng.random(),b.small_rng.random())
        self.assertEqual(a.web_rng.random(),b.web_rng.random())
        self.assertNotEqual(a.web_rng.getstate(),p.web_rng.getstate())
        self.assertEqual(a.micro,p.micro)
        self.assertEqual(b.limit,506)
        with self.assertRaises(ValueError):
            install(world(),'room',future=-1)
