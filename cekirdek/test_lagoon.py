import unittest
from dataclasses import replace
from lagoon import Lagoon, Settings, Remains
from lagoon_view import Session, snapshot
from agents import Plant

class LagoonTests(unittest.TestCase):
    def test_egg_matures_once_and_inherits(self):
        w=Lagoon(42)
        a=w.prey[0]
        w.prey=[a]
        w.predators=[]
        a.energy=200
        a.age=50
        w.manage_population()
        egg=w.eggs[0]
        self.assertEqual(egg.child.parent,a.id)
        self.assertEqual(egg.child.family,a.family)
        self.assertEqual(a.energy+egg.child.energy,200)
        self.assertEqual(w.births,[0,0])
        a.alive=False
        w.step=egg.due-1
        w.manage_population()
        self.assertFalse(w.prey)
        w.update()
        self.assertEqual(w.births,[1,0])
        self.assertEqual(w.prey,[egg.child])
        self.assertFalse(w.eggs)
        w.update()
        self.assertEqual(w.births,[1,0])

    def test_kill_and_scavenge_no_double_credit(self):
        w=Lagoon()
        p,a=w.predators[0],w.prey[0]
        w.predators,w.prey=[p],[a]
        w.plants=[]
        p.x,p.y=a.x,a.y
        a.energy=73
        w.update_interactions()
        self.assertEqual(w.hunts,1)
        self.assertFalse(a.alive)
        self.assertLessEqual(p.gut+w.scraps[0].amount,73)
        p.energy=50
        p.gut=0
        w.prey=[]
        w.update_interactions()
        self.assertEqual(w.tally['scavenged'],1)
        self.assertFalse(w.scraps)
        w.update_interactions()
        self.assertEqual(w.tally['scavenged'],1)

    def test_no_meat_and_seed_bank(self):
        w=Lagoon(42,Settings(carrion=False))
        w.leave_food(w.prey[0])
        self.assertFalse(w.scraps)
        w.plants=[]
        w.update_plants()
        self.assertGreater(len(w.plants),0)
        w.tune(carrion=True)
        w.leave_food(w.prey[0])
        for i in range(91):
            w.update_plants()
        self.assertFalse(w.scraps)

    def test_digest_fat_loss_and_release(self):
        w=Lagoon()
        a=w.prey[0]
        a.energy=180
        a.gut=25
        for i in range(70):
            old=a.energy+a.gut+a.reserve
            w.digest(a)
            self.assertLessEqual(a.energy+a.gut+a.reserve,old+1e-10)
        self.assertAlmostEqual(a.reserve,a.genes.storage)
        a.energy=15
        w.digest(a)
        self.assertEqual(a.energy,18)
        self.assertAlmostEqual(a.reserve,a.genes.storage-3)

    def test_social_wrap_switch(self):
        w=Lagoon()
        a,b=w.prey[:2]
        a.x,a.y,a.angle=59,20,0
        b.x,b.y,b.angle=1,20,1
        w.social_forces([a,b])
        self.assertGreater(a.angle,0)
        angle=a.angle
        w.tune(flocking=False)
        w.social_forces([a,b])
        self.assertEqual(angle,a.angle)

    def test_checkpoint_repeats_both_streams(self):
        s=Session(62)
        s.command(dict(op='run',n=60))
        s.command(dict(op='bookmark'))
        expected=s.command(dict(op='run',n=100))
        s.command(dict(op='new',seed=18,settings={'size':.8}))
        s.command(dict(op='restore'))
        self.assertEqual(s.command(dict(op='run',n=100)),expected)
        s.command(dict(op='restore'))
        s.command(dict(op='tune',changes={'richness':.25}))
        self.assertNotEqual(s.command(dict(op='run',n=100))['frame'],expected['frame'])

    def test_clone_keeps_genome_not_state(self):
        s=Session(75)
        s.command(dict(op='run',n=15))
        founder=s.world.prey[0]
        s.command(dict(op='found',id=founder.id))
        w=s.world
        self.assertEqual(w.step,0)
        self.assertEqual(len({a.family for a in w.prey}),1)
        self.assertEqual(len({a.id for a in w.prey}),24)
        for a in w.prey:
            self.assertEqual(a.brain.connections,founder.brain.connections)
            self.assertIsNot(a.brain.connections,founder.brain.connections)
            self.assertEqual(a.genes,founder.genes)
            self.assertEqual((a.age,a.reserve,a.gut),(0,0,0))
        self.assertEqual(len({a.family for a in w.predators}),5)

    def test_empty_torus(self):
        w=Lagoon(42)
        w.prey.clear()
        w.predators.clear()
        w.update()
        self.assertEqual(snapshot(w,{})['a'],[])

    def test_legacy_speed_gene_preserved(self):
        w=Lagoon(62)
        a=w.prey[0]
        a.genes=replace(a.genes,size=1.4)
        a.mutation_rate=0.
        w.update()
        a.age=50
        a.energy=210
        w.manage_population()
        self.assertAlmostEqual(w.eggs[0].child.natal_speed,a.natal_speed)
    def test_portable_genome_and_invalid_edges(self):
        s=Session(62)
        source=s.command(dict(op='genome',id=6))
        s.command(dict(op='new',seed=33,settings={},genome=source))
        for a in s.world.prey:
            self.assertEqual(a.family,6)
            clone=s.command(dict(op='genome',id=a.id))
            for k in ('genes','brain','traits','speed'):
                self.assertEqual(clone[k],source[k])
        w=s.world
        source['brain']['edges'].append([4,1000000000,1.0])
        with self.assertRaises(ValueError):
            s.command(dict(op='new',seed=34,settings={},genome=source))
        self.assertIs(w,s.world)
