import copy
from dataclasses import replace
from itertools import combinations
from statistics import mean
from unittest import TestCase
from unittest.mock import patch

from agents import Plant
from reef import niches, genome
from reef.model import Bays, Experiment, chance, category
from reef.ocean import experiment
from reef.playback import Run, Session, frame
from reef.isolation import assay, measure, checks


class NicheTest(TestCase):
    def setUp(self):
        self.r = Run(replace(experiment(),niches=True))
        self.sea, = self.r.w.pools
        self.a,self.b = self.sea.prey[:2]

    def test_neutral_start_and_validation(self):
        self.assertEqual(niches.efficiency(self.a,False),1.)
        self.assertEqual(niches.efficiency(self.b,True),1.)
        self.assertEqual(self.r.history[0]['niche']['observed'],0)
        for opts in [dict(niches=True),dict(niches=1),dict(mode='nursery')]:
            with self.assertRaises(ValueError):
                Experiment(**opts)
        self.assertNotIn('niche',measure(Bays(experiment())))

    def test_tradeoff_is_continuous(self):
        l,r = self.a,self.b
        l.jaw,r.jaw=0.,1.
        self.assertGreater(niches.efficiency(l,False),niches.efficiency(r,False))
        self.assertGreater(niches.efficiency(r,True),niches.efficiency(l,True))
        l.eco,r.eco=.499999,.500001
        l.jaw=r.jaw=.45
        self.assertAlmostEqual(niches.efficiency(l,True),niches.efficiency(r,True),places=5)

    def test_low_return_food_left_for_others(self):
        a,s=self.a,self.sea
        p=next(p for p in s.plants if niches.is_attached(s.atlas,p.x,p.y))
        a.jaw=a.eco=0.
        a.selectivity=1.
        a.gut=5.
        a.energy=140.
        a.x,a.y=p.x,p.y
        with patch.object(s,'near_plants',return_value=[p]):
            s.feed([a])
            self.assertTrue(p.alive)
            a.energy=50.
            s.feed([a])
            self.assertFalse(p.alive)
            self.assertEqual(a.film,1)
            self.assertEqual(a.film,s.tally['film'])
            self.assertAlmostEqual(a.gut,5.+a.film_gain)

    def test_local_cue_and_habitat_tracking(self):
        s,a=self.sea,self.a
        s.prey=[a]
        a.sight=4
        a.angle=0.
        a.jaw=a.eco=a.plasticity=0.
        a.fidelity=1.
        for i in range(6,132):
            a.x,a.y=i+.2,35.45
            niches.steer(s)
            if a.angle:break
        self.assertNotEqual(a.angle,0.)
        a.fidelity=0.
        before=a.angle
        niches.steer(s)
        self.assertEqual(before,a.angle)

    def test_two_parent_traits_and_local_rearing(self):
        self.a.mutation_rate=self.b.mutation_rate=0.
        for k in niches.TRAITS:
            setattr(self.a,k,.1)
            setattr(self.b,k,.95)
        children=[self.sea.lay(self.a,self.b) for _ in range(5)]
        for c in children:
            self.assertEqual(c.nursery,self.sea.atlas.targets[self.sea.habitat(c)])
            self.assertEqual(c.plankton+c.film,0)
            self.assertTrue(all(0.<=getattr(c,k)<=1. for k in niches.TRAITS))
            self.assertEqual(self.r.w.archive[c.id]['niche'],niches.describe(c))

    def test_nursery_assay_matches_mating_function(self):
        sample=self.sea.prey[:12]
        inside,across=[],[]
        for i,a in enumerate(sample):
            a.eco=.3 if i<6 else .7
            a.plasticity=.5
        for a,b in combinations(sample,2):
            v=chance(a,b,'nursery')
            self.assertEqual(v,chance(b,a,'nursery'))
            (across if category(a,b)==1 else inside).append(v)
        self.assertAlmostEqual(assay(sample,'nursery'),1-mean(across)/mean(inside))
        for a in sample:
            a.plasticity=0.
        self.assertAlmostEqual(assay(sample,'nursery'),assay(sample,'linked'))

    def test_import_export_and_bad_traits(self):
        data=genome.pack(self.a)
        data['reef']['strategy']['jaw']=.177
        clone=Run(replace(experiment('delta'),niches=True),data)
        self.assertEqual(clone.w.animals[0].jaw,.177)
        self.assertEqual(genome.pack(clone.w.animals[1])['reef']['strategy'],data['reef']['strategy'])
        bad=copy.deepcopy(data)
        for v in [2.,-1.,True,float('nan')]:
            bad['reef']['strategy']['plasticity']=v
            with self.assertRaises(ValueError):
                genome.parse(bad)

    def test_branch_no_reseed_and_resume(self):
        r=Run(experiment('ridge'))
        r.advance(55)
        f=frame(r.w)
        self.assertNotIn('niche',r.history[-1])
        niches.branch(r,'niche')
        self.assertEqual(f['pools'][0]['a'],[a[:8] for a in frame(r.w)['pools'][0]['a']])
        self.assertEqual(f['pools'][0]['e'],frame(r.w)['pools'][0]['e'])
        self.assertEqual(f['pools'][0]['p'],[a[:2] for a in frame(r.w)['pools'][0]['p']])
        self.assertTrue(all(hasattr(a,'jaw') for a in r.w.animals))
        saved=r.freeze()
        r.advance(60)
        v=Run.load(saved)
        v.advance(60)
        self.assertEqual(r.state(),v.state())
        self.assertEqual(checks(measure(r.w)),checks(measure(v.w)))
        self.assertEqual(sum(r.history[-1]['niche']['diet']),r.history[-1]['niche']['observed'])

    def test_safe_record_selector(self):
        s=Session(experiment())
        for key,arm,t in [('../','control',6000),('ridge','wrong',6000),('delta','control',0)]:
            with self.assertRaises(ValueError):
                s.command(dict(op='ocean_checkpoint',terrain=key,arm=arm,step=t))
        self.assertEqual(s.run.w.step,0)
