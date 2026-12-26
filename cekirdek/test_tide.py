"""Checks for free feeding mode and paired benchmark consistency."""
import csv
from dataclasses import replace
from pathlib import Path
import unittest

from lagoon_view import Session, snapshot
from tide import Tide,TideSettings,can_pursue,record_intake

class TideTests(unittest.TestCase):
    def test_one_population(self):
        w=Tide()
        self.assertEqual(len(w.population),29)
        self.assertFalse(w.predators)
        a=w.population[0]
        self.assertEqual(len({p.id for p in w.population}),29)
        for p in w.population:
            self.assertEqual(a.brain.connections,p.brain.connections)
            self.assertEqual(a.genes,p.genes)
            self.assertEqual(a.natal_speed,p.natal_speed)
            self.assertFalse(can_pursue(p,0))
            self.assertEqual(p.energy,120)
        self.assertEqual(w.summary()['waiting'],29)

    def test_intake_is_not_a_genotype(self):
        w=Tide()
        a=w.population[0]
        w.consume(a,0,9)
        self.assertEqual(record_intake(a,0)[0],0)
        w.step=100
        w.consume(a,2,3)
        self.assertEqual(record_intake(a,100)[0],1)
        self.assertEqual(record_intake(a,200)[0],2)
        self.assertEqual(w.hunts,0)
        self.assertEqual(record_intake(a,300)[0],3)
        self.assertAlmostEqual(a.genes.meat,.3)

    def test_parent_and_cooldown(self):
        w=Tide(82)
        a,b,c=w.population[:3]
        w.prey=[a,b,c]
        w.plants.clear()
        w.food.clear()
        for p in w.population:
            p.x,p.y=0,0
            p.age=80
        b.parent=a.id
        a.genes=replace(a.genes,meat=.75)
        c.x=59.6
        w.update_interactions()
        self.assertTrue(b.alive)
        self.assertFalse(c.alive)
        self.assertEqual(w.first_hunt[:3],(0,a.id,c.id))
        a.gut=0
        b.parent=None
        w.prey=[a,b]
        w.step=31
        w.update_interactions()
        self.assertTrue(b.alive)
        w.step=32
        w.update_interactions()
        self.assertFalse(b.alive)

    def test_hunger_and_age(self):
        w=Tide()
        a=w.population[0]
        a.genes=replace(a.genes,meat=.42)
        self.assertFalse(can_pursue(a,0))
        a.age=45
        self.assertTrue(can_pursue(a,0))
        a.energy=170
        self.assertFalse(can_pursue(a,0))

    def test_mutation_control(self):
        w=Tide(87,TideSettings(diet_mutation=False))
        a=w.population[0]
        a.mutation_rate=.5
        samples=[]
        for i in range(30):
            a.energy=240
            c=a.reproduce(100+i)
            w.prepare_child(a,c)
            self.assertEqual(a.genes.meat,c.genes.meat)
            samples.append(c.genes.size)
        self.assertGreater(len(set(samples)),1)

    def test_vision_sign_and_torus(self):
        w=Tide()
        a,b=w.population[:2]
        w.prey=[a,b]
        w.plants.clear()
        a.x,a.y,a.angle,a.age=59,10,0,50
        b.x,b.y,b.angle=1,10,3.14159
        a.genes=replace(a.genes,meat=.65)
        w.sense_targets()
        self.assertGreater(max(a.vision),0)
        self.assertLess(min(b.vision),0)
        a.energy=190
        w.sense_targets()
        self.assertFalse(a.vision.any())
        self.assertFalse(b.vision.any())

    def test_restore_import_and_replay(self):
        s=Session(87,True)
        s.command(dict(op='run',n=60))
        s.command(dict(op='bookmark'))
        expected=s.command(dict(op='run',n=80))
        s.command(dict(op='restore'))
        self.assertEqual(expected,s.command(dict(op='run',n=80)))
        data=s.command(dict(op='genome',id=s.world.population[0].id))
        self.assertEqual(data['role'],'organism')
        s.command(dict(op='new',seed=200,settings={},genome=data))
        self.assertEqual(s.world.summary()['families'],1)
        self.assertEqual(s.world.summary()['waiting'],29)

    def test_paired_trial_prefix(self):
        def read(name):
            with (Path(__file__).resolve().parent.parent/'veri'/(name+'.csv')).open(encoding='utf-8-sig') as f:
                return list(csv.DictReader(f))
        short=read('tide-results-history')
        prefix=[r for r in read('tide-long-history') if int(r['step'])<=3000]
        self.assertEqual(short,prefix)
        self.assertTrue(all(r['hunts']=='0' for r in read('tide-long') if r['mutable']=='0'))

    def test_first_encounter(self):
        w=Tide(87)
        for _ in range(1391):
            w.update()
        self.assertEqual(w.first_hunt[:4],(1391,53,22,1))
        frame=snapshot(w,{})
        self.assertEqual(frame['s']['hunts'],1)
        a=next(a for a in frame['a'] if a[0]==53)
        self.assertEqual(a[10:14],[3,1,0,1])
    def test_rules_switch(self):
        w=Tide(86,TideSettings(allow_hunts=False))
        a,b=w.population[:2]
        w.prey=[a,b]
        w.plants.clear()
        a.genes=replace(a.genes,meat=.75)
        a.age=90
        b.x,b.y=a.x,a.y
        w.sense_targets()
        w.update_interactions()
        self.assertEqual(w.hunts,0)
        self.assertTrue(b.alive)
        w.tune(allow_hunts=True)
        w.update_interactions()
        self.assertEqual(w.hunts,1)

    def test_common_egg_without_role(self):
        w=Tide(86)
        a=w.population[0]
        a.genes=replace(a.genes,meat=.91)
        a.age=62
        a.energy=240
        w.manage_population()
        self.assertEqual(len(w.eggs),1)
        w.step=14
        w.manage_population()
        self.assertEqual(len(w.population),30)
        self.assertFalse(w.predators)
        self.assertEqual(w.population[-1].meals,[0,0,0])
        self.assertEqual(w.population[-1].parent,a.id)
