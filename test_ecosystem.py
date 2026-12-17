import unittest
from ecosystem import Ecosystem
from arena_free import FreeWorld

class EcologyTests(unittest.TestCase):
    def test_reflex_is_optional(self):
        old=FreeWorld(500,42)
        old.update()
        self.assertTrue(all(a.speed==0 for a in old.predators))
        new=Ecosystem(42)
        new.update()
        self.assertTrue(all(a.speed>0 for a in new.predators))

    def test_digest(self):
        w=Ecosystem(42)
        p=w.predators[0]
        w.predators=[p]
        w.prey=w.prey[:2]
        for a in w.prey:
            a.x,a.y=p.x,p.y
        for i,expected in [(1,1),(32,1),(33,2)]:
            w.step=i
            w.update_interactions()
            self.assertEqual(p.kills,expected)

    def test_maturation(self):
        w=Ecosystem(42)
        a=w.prey[0]
        a.energy=250
        a.age=44
        self.assertFalse(a.can_reproduce())
        a.age=45
        self.assertTrue(a.can_reproduce())
        w.prey=[a]
        w.predators=[]
        w.manage_population()
        self.assertEqual(w.births,[1,0])
        self.assertEqual(w.prey[-1].parent,a.id)
        self.assertGreater(w.prey[-1].cruise,0)
        self.assertFalse(w.predators)

    def test_season(self):
        w=Ecosystem(42)
        self.assertEqual(w.abundance,1)
        w.step=200
        self.assertAlmostEqual(w.abundance,.1)
        w.step=400
        self.assertEqual(w.abundance,1)
