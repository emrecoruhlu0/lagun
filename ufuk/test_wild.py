import math
import unittest
from types import SimpleNamespace as Obj
from .wild import Wild,body


def swimmer(i=1,x=1.,y=2.,z=3.):
    a=Obj(id=i,x=x,y=y,z=z,vz=0.,max_speed=2.,energy=150.,alive=True,size=1.,speed=2.,angle=0.,fov=140.,sight=8.,twilight=.4)
    body(a)
    return a


class PhysicsTests(unittest.TestCase):
    def setUp(self):
        from collections import Counter
        self.p=p=Wild.__new__(Wild)
        p.width,p.height=p.dimensions=(300,180)
        p.box=(300,180,120)
        p.sun=1.
        p.pitch={}
        p.physical=Counter()
        p.detritus=[0.]*240
        p.floor=lambda x,y:12.

    def test_view(self):
        p=self.p
        a,b=swimmer(),swimmer(2,6.)
        self.assertTrue(p.visible(a,b))
        a.angle=math.pi
        self.assertFalse(p.visible(a,b))
        a.angle=0.
        p.floor=lambda x,y:2. if x==3 else 12.
        self.assertFalse(p.visible(a,b))
        p.floor=lambda x,y:12.
        b.x=8.8
        self.assertTrue(p.visible(a,b))
        p.detritus[0]=50.
        self.assertFalse(p.visible(a,b))
        b.x=299.
        a.angle=math.pi
        self.assertTrue(p.visible(a,b))

    def test_contact_and_swimming(self):
        p=self.p
        a,b=swimmer(),swimmer(2)
        p.prey=[a,b]
        p.check_collisions()
        self.assertLess(a.x,b.x)
        self.assertAlmostEqual(a.x+b.x,2.)
        a.angle=math.pi/2
        dx,dy=p.swim(a,[0.]*5,.8)
        self.assertGreater(dx,0)
        self.assertGreater(dy,dx)
        self.assertLess(math.hypot(dx,dy),1.6)
        a.speed=0.
        self.assertGreater(math.hypot(*p.swim(a,[0.]*5,.8)),0)

    def test_simultaneous_contact(self):
        p=self.p
        a,b=swimmer(1,299.),swimmer(2,1.)
        p.start={1:(1.,2.,3.),2:(299.,2.,3.)}
        self.assertTrue(p.in_reach(a,b,.3))
        b.z=6.
        self.assertFalse(p.in_reach(a,b,.3))
        self.assertEqual(p.physical['swept'],1)

    def test_effort_and_recovery(self):
        p=self.p
        a=swimmer()
        p.scent=[]
        for _ in range(100):
            a.speed=2.
            p.swim(a,[0.,1.,0.,0.,0.],.8)
        self.assertGreater(p.physical['rest'],0)
        self.assertLess(a.oxygen,1.)
        a.wound=.4
        for _ in range(100):
            a.speed=0.
            p.swim(a,[0.]*5,.8)
        self.assertAlmostEqual(a.wound,0.)
        self.assertAlmostEqual(a.oxygen,1.)
        self.assertTrue(p.scent)

    def test_synchronized_signals(self):
        p=self.p
        p.step=1
        p.lab=Obj(cfg=Obj(currents=1.))
        p.atlas=Obj(cells=[(0,90,0)]*(300*180))
        p.scent,p.next_sound=[],[]
        p.update_pheromones()
        p.listener=swimmer()
        p.add_sound(1.,2.,.8)
        p.add_pheromone(1.,2.,.5)
        p.listener=swimmer(2)
        self.assertEqual(p.get_sound_level(1.,2.),0.)
        self.assertEqual(p.get_pheromone_level(1.,2.),0.)
        p.update_pheromones()
        self.assertGreater(p.scent[0][0],1.)
        self.assertGreater(p.get_sound_level(1.,2.),0.)
        self.assertGreater(p.get_pheromone_level(1.,2.),0.)
        p.listener=swimmer()
        self.assertEqual(p.get_sound_level(1.,2.),0.)
        p.update_pheromones()
        p.listener=swimmer(2)
        self.assertEqual(p.get_sound_level(1.,2.),0.)

    def test_nonlethal_contact(self):
        from unittest.mock import patch
        from .balance import Balanced
        from random import Random
        p=self.p
        p.step,p.web_rng,p.incidents=1,Random(1),[]
        a,b=swimmer(),swimmer(2)
        a.fang=.95
        with patch.object(Balanced,'strike',return_value=set()):
            p.strike(b,[(a,'pursuit')])
            self.assertEqual(b.wound,0.)
        with patch.object(Balanced,'strike',return_value={1}):
            p.strike(b,[(a,'pursuit')])
            self.assertGreater(b.wound,0.)
            self.assertEqual(p.incidents[0][:3],['wound',2,[1]])


def compare(sea,steps=32):
    """Technical regression only. Independent global generators via reload."""
    from tempfile import TemporaryDirectory
    from .journal import restore,ARCHIVES,Journal
    from .world import pack,load
    from .wild import install
    r=restore(ARCHIVES/f'V-Bal4-{sea}-198000-200000.sqlite',200000)
    p=r.w.pools[0]
    # Keep the active actors, memory, ecology and all PRNG streams intact.
    r.w.archive={a.id:r.w.archive[a.id] for a in p.prey+[e.child for e in p.eggs]}
    p.ancestors={a.id:p.ancestors[a.id] for a in p.prey}
    r.history=r.history[-1:]
    source=pack(r)
    for new in (False,True):
        r=load(source)
        p=r.w.pools[0]
        born,hunted=p.births[0],p.hunts
        if new:
            install(p)
        with TemporaryDirectory() as work:
            log=Journal(r,directory=work,kind='test')
            log.advance(r,steps)
            log.close()
            expected=pack(r)
            assert pack(restore(log.file))==expected
            if new:
                from contextlib import closing
                from .journal import readonly
                from .poses import unpack
                with closing(readonly(log.file)) as db:
                    for row in db.execute('select * from steps order by t'):
                        f=unpack(row)
                        assert len(f['a'])==row['pop'] and len(f['b'])==row['plants']
                        assert len(f['e'])==row['eggs'] and f['m']['t']==row['t']
                assert len(f['micro'])==len(p.micro)
            print(sea,'new' if new else 'old',p.step,len(p.prey),p.births[0]-born,p.hunts-hunted,
                  round(sum(a.energy for a in p.prey)/len(p.prey),2),getattr(p,'physical',{}),flush=True)


if __name__=='__main__':
    for name in ('Reference','Straits'):
        compare(name)
