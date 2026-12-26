import json
import hashlib
from types import SimpleNamespace
from zipfile import ZipFile
import unittest
import numpy as np
from duzen import yer
from pelagic.volume import squared,offset
from .world import ROOT,ARMS,fork,load,pack,frame,source,engine
from .geography import Basin,basin,LANDMARKS
from .fauna import begin,Fauna
from .neural import graph,listen


class Wide(unittest.TestCase):
    def test_originals(self):
        with ZipFile(ROOT/'onceki-kaynaklar.zip') as backup:
            for key,digest in json.loads((ROOT/'originals.json').read_bytes()).items():
                f=ROOT.parent/key if '/' in key else yer(key)
                if key in backup.namelist():
                    data=backup.read(key)
                elif f.is_file() or key.endswith('.gz'):
                    data=f.read_bytes()
                    if f.suffix=='.cmd': # baslat/ klasörüne taşınınca yalnız bu satır değişti
                        data=data.replace(b'"%~dp0.."',b'"%~dp0"')
                else:
                    continue # stand-alone package does not include the legacy viewers
                self.assertEqual(hashlib.sha256(data).hexdigest(),digest,key)

    def test_variation(self):
        a=basin(1.)
        self.assertEqual(a.zone.shape,(180,300))
        self.assertEqual(a.relief.shape,(540,900))
        self.assertEqual(len(LANDMARKS),8)
        self.assertTrue(np.array_equal(a.relief,Basin(1.).relief))
        blocks=a.relief.reshape(12,45,20,45).transpose(0,2,1,3).reshape(240,-1)
        self.assertEqual(len(np.unique(blocks,axis=0)),240)
        for axis,shift in [(0,270),(1,450)]:
            self.assertLess(np.mean(a.relief==np.roll(a.relief,shift,axis)),.04)

    def test_edges(self):
        a=SimpleNamespace(x=.25,y=.125,z=1.)
        b=SimpleNamespace(x=299.75,y=179.875,z=3.)
        self.assertEqual(offset(a,b,(300,180)),(-.5,-.25,2.))
        self.assertEqual(squared(a,b,(300,180)),4.3125)
        b.x,b.y=149.75,89.875
        self.assertEqual(squared(a,b),4.3125)
        self.assertGreater(squared(a,b,(300,180)),29000)

    def test_origin(self):
        for arm in ARMS:
            with self.subTest(arm=arm):
                raw=source(arm).read_bytes()
                old=engine.load(raw).w.pools[0]
                self.assertEqual(old.box,(150,90,120))
                r=fork(arm)
                p,=r.w.pools
                self.assertEqual(p.box,(300,180,120))
                self.assertFalse(p.walls)
                self.assertEqual(p.limit,506)
                self.assertEqual(p.plant_limit,3752)
                for a,b in zip(p.prey,old.prey,strict=True):
                    self.assertEqual((a.x,a.y),(b.x+76,b.y+46))
                    self.assertEqual((a.id,a.age,a.energy,graph(a)),(b.id,b.age,b.energy,graph(b)))
                    self.assertTrue(.45<=a.z<=p.floor(a.x,a.y)-.45)
                m=frame(r,{})['m']
                self.assertEqual(m['outside']+m['episodes']+m['born']+m['lost'],0)
                if arm=='F2':
                    self.assertEqual((m['seedbank'],m['released']),(35927,0))
                with self.assertRaises(ValueError):
                    load(raw)

    def test_resume(self):
        for arm in (*ARMS,'V'):
            with self.subTest(arm=arm):
                r=begin() if arm=='V' else fork(arm)
                raw=pack(r)
                r.advance(4)
                expected=frame(r,{})
                other=load(raw)
                p,=other.w.pools
                self.assertEqual(p.fork['arm'],arm)
                listen(p)
                other.advance(4)
                self.assertEqual(frame(other,{}),expected)
                self.assertEqual(p.prey[0].brain.stimulus.size,p.prey[0].brain.input_size)
                if arm=='V':
                    self.assertIsInstance(p,Fauna)
                    self.assertEqual(sum(expected['m']['forms']),expected['m']['pop'])
                    self.assertEqual(len(set(a.form for a in p.prey)),4)

if __name__=='__main__':
    unittest.main()
