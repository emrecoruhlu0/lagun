import unittest
from types import SimpleNamespace
import numpy as np
from reef.isolation import assay
from pelagic.volume import encounters,squared
from .world import load,path,pack,configure_capacity


class Capacity(unittest.TestCase):
    def test_limit_is_explicit_and_persistent(self):
        r=load(path('A',66000).read_bytes())
        p,=r.w.pools
        self.assertEqual(p.limit,506)
        for bad in [True,505,4097,1.,-1]:
            with self.assertRaises(ValueError):
                configure_capacity(p,bad)
        configure_capacity(p,1024)
        r.advance(2)
        s=load(pack(r))
        self.assertEqual(s.w.pools[0].limit,1024)
        self.assertLessEqual(len(p.prey)+len(p.eggs),1024)
        self.assertGreater(len(p.eggs),1)
        with self.assertRaises(ValueError):
            configure_capacity(p,506)

    def test_ordered_pairs(self):
        rng=np.random.default_rng(19)
        group=[SimpleNamespace(id=i,kin={i,i//2},x=x*300,y=y*180,z=z*30)
               for i,(x,y,z) in enumerate(rng.random((640,3)),1)]
        group[-1].x,group[-1].y,group[-1].z=0.,0.,1.
        group[0].x,group[0].y,group[0].z=299.,179.,1.
        group[-1].kin={640}
        group[0].kin={1}
        actual=[(a.id,b.id) for a,b in encounters(group,10,(300,180))]
        expected=[]
        while len(group)>1:
            a=group.pop()
            for k,b in enumerate(group):
                if a.kin.isdisjoint(b.kin) and squared(a,b,(300,180))<=100:
                    expected.append((a.id,group.pop(k).id))
                    break
        self.assertEqual(actual,expected)
        self.assertEqual(actual[0],(640,1))

    def test_assay_blocks(self):
        r=load(path('A',66000).read_bytes())
        adults=r.w.animals
        for mode in ('linked','independent','nursery','random'):
            self.assertAlmostEqual(assay(adults,mode),assay(adults,mode,block=45),places=13)
        self.assertIsNone(assay([], 'linked'))
        self.assertIsNone(assay(adults[:1],'linked',block=1))
