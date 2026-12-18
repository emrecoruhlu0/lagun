from contextlib import closing
from tempfile import TemporaryDirectory
import json
import unittest
import numpy as np
from .journal import ARCHIVES,Journal,restore,readonly,metadata,observation
from .straits import straits,start_survey,STRAITS,ORIGINAL,Straits
from .world import pack,load

SOURCE=ARCHIVES/'V-Web-98000-100000.sqlite'


class SurveyTests(unittest.TestCase):
    def test_surface(self):
        a,b=straits(.8),Straits(.8)
        self.assertEqual(a.bed,b.bed)
        self.assertEqual(a.public(None),b.public(None))
        self.assertTrue(all(n>20 for n in a.area))
        z=np.asarray(a.bed)
        self.assertGreater((z<=500).sum(),500)
        self.assertGreater((z>2600).sum(),400)
        self.assertTrue(280<=z.min()<z.max()<=3000)
        print('bed',z.min(),z.max(),a.area,flush=True)

    def test_siblings(self):
        with closing(readonly(SOURCE)) as db:
            raw=db.execute('select content from anchors where t=100000').fetchone()[0]
        def follow(r):
            rows=[]
            prev=None
            for j in range(6):
                if j:r.advance(1)
                prev,row=observation(r,prev)
                events=json.loads(row[-3])
                events.pop('cohorts',None)
                rows.append((row[:-3],events,row[-2]))
            return rows
        baseline=load(raw)
        self.assertEqual(pack(baseline),raw)
        old=follow(baseline)
        ref=start_survey(load(raw),ORIGINAL)
        self.assertEqual(follow(ref),old)
        world=load(raw)
        p,=world.w.pools
        def snapshot():
            return [(a.id,a.x,a.y,a.energy,a.generation,a.eco,a.form,a.brain.rounds)
                    for a in p.prey+[e.child for e in p.eggs]]
        before=snapshot()
        oldbed=p.bed
        original=observation(world,None)[1]
        start_survey(world,STRAITS)
        self.assertEqual(before,snapshot())
        self.assertNotEqual(p.bed,oldbed)
        self.assertEqual(len(p.plants),2807)
        for a in p.prey+[e.child for e in p.eggs]+p.scraps+p.plants:
            self.assertTrue(.45<=a.z<=p.floor(a.x,a.y)-.45)
        row=observation(world,None)[1]
        self.assertEqual(json.loads(row[-3])['neural'],json.loads(original[-3])['neural'])
        self.assertEqual(len(json.loads(row[-3])['cohorts']),503)
        with self.assertRaises(ValueError):start_survey(world,STRAITS)
        packed=pack(world)
        self.assertEqual(pack(load(packed)),packed)
        self.assertNotEqual(follow(load(packed))[-1][-1],old[-1][-1])
        with TemporaryDirectory() as folder:
            r=load(packed)
            j=Journal(r,directory=folder,kind='experiment',parent=SOURCE.stem)
            j.advance(r,4)
            j.anchor(r)
            j.advance(r,3)
            j.anchor(r)
            final=pack(r)
            j.close('complete')
            with closing(readonly(j.file)) as db:
                self.assertEqual(metadata(db)['survey']['geography'],STRAITS)
            mid=restore(j.file,100005)
            mid.advance(2)
            self.assertEqual(final,pack(mid))
            self.assertEqual(mid.w.pools[0].bed,p.bed)
            self.assertEqual(load(raw).w.pools[0].bed,oldbed)


if __name__=='__main__':
    unittest.main()
