"""Mechanical checks, independent of which strategy or phenotype wins."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import gzip
import json
import unittest
from pelagic.branch import resume, freeze
from pelagic.volume import Volume
from .engine import ARMS,SOURCE,START,branch,frame,pack,load,stats
from .viewer import Lab


def digest(blob):
    return hashlib.sha256(gzip.decompress(blob)).hexdigest()


class ForkTests(unittest.TestCase):
    def test_existing_engine_is_the_reference(self):
        src=SOURCE.read_bytes()
        r=resume(src)
        r.advance(14)
        expected=digest(freeze(r))
        a=branch('A')
        self.assertIs(type(a.w.pools[0]),Volume)
        a.advance(14)
        self.assertEqual(expected,digest(freeze(a)))
        self.assertEqual(src,SOURCE.read_bytes())

    def test_shared_world_and_no_new_founders(self):
        src=SOURCE.read_bytes()
        before=resume(src)
        reference=json.loads(gzip.decompress(freeze(before)))
        for arm in ARMS:
            r=branch(arm)
            self.assertEqual(r.w.step,START)
            p,=r.w.pools
            self.assertEqual((len(p.prey),len(p.eggs),len(p.plants)),(501,5,846))
            new=json.loads(gzip.decompress(freeze(r)))
            if arm=='G':
                q=new['state']['pools'][0]
                for row in q['actors']+[e[1] for e in q['eggs']]:
                    for k in ('voice','value','peers','choice','rations','normal','exposure'):
                        del row['fields'][k]
            self.assertTrue(reference==new,arm)

    def test_restart_is_exact_for_all_arms(self):
        for arm in ARMS:
            r=branch(arm)
            r.advance(9)
            cp=pack(r)
            r.advance(15)
            expected=digest(pack(r))
            r=load(cp)
            r.advance(15)
            self.assertEqual(digest(pack(r)),expected,arm)
            self.assertRaises(ValueError,resume,cp)

    def test_F_changes_only_seed_lifetime(self):
        values=[]
        for arm in ('F','F2'):
            r=branch(arm)
            r.advance(35)
            p,=r.w.pools
            self.assertTrue(p.seeds)
            self.assertEqual(p.seeds[0][1]-p.seeds[0][0],128 if arm=='F' else 1198)
            values.append(frame(r,{}))
            m=stats(r)
            self.assertGreater(m['sprouts'],0)
            self.assertGreater(m['guardSD'],0)
            self.assertEqual(m['plants'],846+m['sprouts']-m['grazed']-m['withered'])
            self.assertEqual(m['seedbank'],m['released']-m['sprouts']-m['expired'])
            p.seeds.clear()
            p.plants.clear()
            r.advance(3)
            self.assertEqual(len(p.plants),0)
        self.assertTrue(values[0]==values[1])

    def test_G_learning_and_recognition(self):
        r=branch('G')
        p,=r.w.pools
        a=p.prey[0]
        a.choice=[7422,0,1]
        a.rations=14.
        p.remember(a)
        self.assertGreater(a.value[0],0)
        self.assertEqual(a.value[1],0)
        self.assertEqual(a.peers[0][0],7422)
        a.rations=0.
        old=a.value[0]
        a.choice=[7422,0,1]
        p.remember(a)
        self.assertLess(a.value[0],old)
        self.assertEqual(len(a.peers),1)
        r.advance(18)
        m=stats(r)
        self.assertEqual(m['signals'],m['gold']+m['blue'])
        self.assertEqual(m['listeners'],m['approach']+m['avoid'])
        self.assertGreater(m['listeners'],0)
        self.assertGreater(m['lessons'],2)
        self.assertTrue(all(len(v.peers)<=8 for v in p.prey))

    def test_care_has_cost_and_range(self):
        r=branch('G')
        p,=r.w.pools
        a,b=p.prey[:2]
        p.prey=[a,b]
        a.age=100
        b.age=4
        a.energy,b.energy=180.,50.
        b.parent=a.id
        b.second_parent=None
        b.x,b.y=a.x,a.y
        a.z,b.z=1.,12.
        p.care()
        self.assertEqual((a.energy,b.energy),(180.,50.))
        b.z=1.
        p.care()
        self.assertGreater(b.energy,50.)
        self.assertLess(a.energy+b.energy,230.)
        self.assertAlmostEqual(b.energy-50.,(180.-a.energy)*.85)

    def test_session_keeps_separate_positions(self):
        with TemporaryDirectory() as tmp:
            api=Lab(Path(tmp))
            f=api.command(dict(op='open',arm='F'))
            q=dict(arm='F',rev=f['rev'])
            api.command(dict(op='step',n=7,**q))
            saved=api.command(dict(op='save',**q))['saved']
            g=api.command(dict(op='open',arm='G'))
            self.assertEqual(g['frames'][0]['m']['t'],START)
            self.assertRaises(ValueError,api.command,dict(op='step',n=2,**q))
            again=api.command(dict(op='open',arm='F'))
            self.assertEqual(again['frames'][0]['m']['t'],START+7)
            self.assertRaises(ValueError,api.command,dict(op='open',arm='F',source='../'+saved))
            self.assertRaises(ValueError,api.command,dict(op='open',arm='G',source=saved))
            out=api.command(dict(op='open',arm='F',source=saved))
            self.assertEqual(out['frames'],again['frames'])


if __name__=='__main__':
    unittest.main()
