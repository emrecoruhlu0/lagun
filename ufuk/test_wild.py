import math
import unittest
from types import SimpleNamespace as Obj
from .wild import Wild,body


def swimmer(i=1,x=1.,y=2.,z=3.):
    a=Obj(id=i,x=x,y=y,z=z,alive=True,size=1.,speed=2.,angle=0.,fov=140.,sight=8.,twilight=.4)
    body(a)
    return a


class PhysicsTests(unittest.TestCase):
    def setUp(self):
        from collections import Counter
        self.p=p=Wild.__new__(Wild)
        p.width,p.height=p.dimensions=(300,180)
        p.box=(300,180,120)
        p.sun=1.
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
