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

    def test_continuation_preserves_recorded_capacity(self):
        from .world import configure_capacity
        p=install(world(),'race')
        configure_capacity(p,MAIN)
        with self.assertRaises(ValueError):
            configure_capacity(p,506)
        self.assertEqual(p.limit,MAIN)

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


class Defense(unittest.TestCase):
    def setUp(self):
        self.p=p=install(world(),'race')
        p.small_serial=800
        p.small_events=[]
        p.width,p.height=300,180
        p.dimensions=(300,180)
        p.box=(300,180,120)
        p.floor=lambda x,y: 20.
        p.refuges=[[.9]*300 for _ in range(180)]
        p.confusion={}
        self.b=p.micro[0]
        self.a=Item(id=1,x=299.9,y=10.,z=1.,nose=0.,chase=.5,sight=9.,patience=.1,team=.25,twilight=.5)

    def test_guard_tradeoff_and_senses(self):
        a,b,p=self.a,self.b,self.p
        a.nose=0.
        b.guard=(0.,0.,0.)
        reach=p.detection(a,b)
        base=p.small_cost(b)
        b.guard=(.9,.5,.8)
        self.assertGreater(p.small_cost(b),base)
        hidden=p.detection(a,b)
        a.nose=1.
        self.assertLess(hidden,p.detection(a,b))
        self.assertLess(p.detection(a,b),reach)

    def test_hatch_and_burst(self):
        from unittest.mock import patch
        from .defense import neighbors
        a,b,p=self.a,self.b,self.p
        with patch.object(p.small_rng,'random',return_value=.95):
            child=p.split_small(b)
        self.assertEqual(child.guard,b.guard)
        child.x=299.99
        self.assertEqual(neighbors([b,child],[b],p.box,1.)[b.id],[child])
        e=b.energy
        with patch.object(p.small_rng,'random',return_value=0.):
            p.evade(a,b,[child])
        self.assertGreater(b.x,.2)
        self.assertLess(b.energy,e)
        self.assertEqual(p.small_counts['bursts'],1)
        self.assertGreater(p.confusion[b.id],0.)
        self.assertTrue(.45<=b.z<=19.55)

    def test_school_vs_pack(self):
        a,b,p=self.a,self.b,self.p
        b.alert=.95
        a.alive=True
        p.guards={b.id:[a]}
        self.assertEqual(p.strike_odds(b,[a],'pursuit',.5),.5)
        p.guards[b.id].append(Item(id=3,team=1.,alive=True))
        solo=p.strike_odds(b,[a],'pursuit',.5)
        pair=p.strike_odds(b,[a,Item(id=2,team=1.)],'pack',.5)
        self.assertTrue(0<solo<pair<.5)

    def test_controls_unchanged(self):
        self.assertFalse(hasattr(world().micro[0],'guard'))
        self.assertFalse(hasattr(install(world(),'room').micro[0],'guard'))
        b=install(world(),'race',future=41).micro[0]
        self.assertEqual(b.guard,self.b.guard)

class CamouflageControl(unittest.TestCase):
    def draw(self,effect,future=160101):
        p=world()
        first=p.micro[0]
        p.micro=[Small(-i,i%4,first.x,first.y,first.z,0.,28.,.6,.8,2,30) for i in range(1,81)]
        return install(p,'race',future=future,camouflage=effect)

    def test_reshuffle_keeps_values_and_other_traits(self):
        a,b,c=self.draw('active'),self.draw('neutral'),self.draw('active',160137)
        self.assertEqual([x.guard for x in a.micro],[x.guard for x in b.micro])
        self.assertNotEqual([x.guard for x in a.micro],[x.guard for x in c.micro])
        old=world()
        old.micro=[Small(x.id,x.kind,x.x,x.y,x.z,0.,28.,.6,.8,2,30) for x in a.micro]
        install(old,'race',future=160101)
        for kind in range(4):
            before,after=[[x.guard for x in p.micro if x.kind==kind] for p in (old,a)]
            self.assertEqual(sorted(g[0] for g in before),sorted(g[0] for g in after))
            self.assertEqual([g[1:] for g in before],[g[1:] for g in after])
        self.assertEqual(old.small_rng.getstate(),a.small_rng.getstate())
        self.assertNotIn('camouflage',old.fork)

    def test_neutral_has_no_benefit_or_cost(self):
        hunter=Item(id=1,x=.1,y=10.,z=1.,nose=0.,chase=.5,sight=9.,twilight=.5)
        for effect in ('active','neutral'):
            p=self.draw(effect)
            p.width,p.height=300,180
            p.dimensions=(300,180)
            p.floor=lambda x,y: 20.
            p.refuges=[[.9]*300 for _ in range(180)]
            b=p.micro[0]
            results=[]
            for hide in (0.,.9):
                b.guard=(hide,.5,.8)
                results.append((p.small_cost(b),p.detection(hunter,b)))
                self.assertEqual(b.guard,(hide,.5,.8))
            (self.assertEqual if effect=='neutral' else self.assertNotEqual)(*results)

    def test_only_with_defence_and_stream(self):
        for mode,future in (('room',160101),('race',0)):
            with self.assertRaises(ValueError):
                install(world(),mode,future=future,camouflage='neutral')


class ArchivedBranches(unittest.TestCase):
    def test_restoration(self):
        from contextlib import closing
        from .journal import ARCHIVES,readonly,restore,sha
        from .world import pack
        from .defense import Contest
        from .ecology import MODES
        from .survival import anchor
        for sea in ('Straits','Reference'):
            old=ARCHIVES/f'V-Web3-{sea}-155000-160000.sqlite'
            self.assertIs(type(restore(old,155003).w.pools[0]),Web3)
            for mode,model in zip(MODES,(Web3,OpenWeb,Contest),strict=True):
                with self.subTest(sea=sea,mode=mode):
                    f=ARCHIVES/f'V-Eco-{mode}-{sea}-0-160000-162000.sqlite'
                    self.assertIs(type(restore(f,160003).w.pools[0]),model)
                    with closing(readonly(f)) as db:
                        digest=anchor(db,162000)[0]
                    self.assertEqual(sha(pack(restore(f,162000))),digest)
