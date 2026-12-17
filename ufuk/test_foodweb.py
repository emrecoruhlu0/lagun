from contextlib import closing
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from .foodweb import FoodWeb, TRAITS, diet, install, tile
from .journal import ARCHIVES, Journal, metadata, readonly, restore
from .world import frame, load, pack


class WebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = ARCHIVES/'V-R6-regions-75600-77000.sqlite'
        cls.base = restore(cls.source)

    def setUp(self):
        # Local copies for focused interaction tests. No mutation of shared archives.
        import copy
        self.p = install(copy.deepcopy(self.base.w.pools[0]))
        self.a,self.b,self.c = self.p.prey[:3]
        for a in (self.a,self.b,self.c):
            a.kin = frozenset([a.id])
            a.gut = 0.
            a.team = .95
            a.x,a.y,a.z = .12,18.,3.

    def test_local_resource_cycle(self):
        p = self.p
        before = sum(p.minerals)+sum(p.detritus)+sum(p.microbes)
        p.mineralize()
        after = sum(p.minerals)+sum(p.detritus)+sum(p.microbes)
        self.assertAlmostEqual(after+p.flux['export'],before+240*(.096-.011*8))
        s = p.scraps[0]
        old = p.detritus[tile(s)]
        amount = s.amount
        p.scraps = [s]
        s.age = 89
        p.decay_scraps()
        self.assertFalse(p.scraps)
        self.assertAlmostEqual(48*(p.detritus[tile(s)]-old),amount)
        p.minerals = [0.]*240
        p.plants = []
        p.update_plants()
        self.assertFalse(p.plants)

    def test_pack_and_energy_across_seam(self):
        p,a,b,c = self.p,self.a,self.b,self.c
        b.x = 299.9
        before = b.energy+b.reserve+b.gut
        remnants = sum(s.amount for s in p.scraps)
        group = [(a,'pursuit'),(c,'ambush')]
        with patch.object(p.web_rng,'random',return_value=0.):
            self.assertEqual(p.strike(b,group),{a.id,c.id})
            self.assertFalse(p.strike(b,group))
        self.assertFalse(b.alive)
        self.assertEqual(p.flux['pack'],1)
        self.assertEqual(p.hunts,1)
        self.assertEqual(diet(c),'hunter')
        self.assertAlmostEqual(before,a.gut+c.gut+p.flux['waste']*48+
                               sum(s.amount for s in p.scraps)-remnants)
        self.assertEqual([link[2] for link in p.links],[b.id,b.id])

    def test_depth_kin_and_egg_ownership(self):
        p,a,b = self.p,self.a,self.b
        b.z = 10.
        self.assertFalse(p.strike(b,[(a,'ambush')]))
        b.z = a.z
        b.kin = frozenset((b.id,a.id))
        self.assertFalse(p.strike(b,[(a,'pursuit')]))
        eggs = {b.id}
        with patch.object(p.web_rng,'random',return_value=0.):
            self.assertFalse(p.raid_egg(a,b,eggs))
            self.assertTrue(p.raid_egg(self.c,b,eggs))
            self.assertFalse(p.raid_egg(self.c,b,eggs))
        self.assertEqual(p.flux['egg'],1)
        self.assertEqual(diet(self.c),'raider')

    def test_inheritance_and_receipts(self):
        p,a,b = self.p,self.a,self.b
        p.receive(a,0,24,a,'filter')
        self.assertEqual(diet(a),'filter')
        p.receive(a,5,44,a,'pursuit',b.id,2.)
        self.assertGreater(a.level,2.)
        child = p.lay(a,b)
        self.assertEqual(diet(child),'unknown')
        ident,changes,values = p.inherited[-1]
        self.assertEqual(ident,child.id)
        for k in TRAITS:
            value = getattr(child,k)
            self.assertTrue(0<=value<=1)
            if k not in changes:
                self.assertIn(value,(getattr(a,k),getattr(b,k)))

    def test_journal_and_deterministic_restore(self):
        with TemporaryDirectory() as tmp:
            r = restore(self.source)
            p = r.w.pools[0]
            self.assertNotIsInstance(p,FoodWeb)
            install(p)
            log = Journal(r,directory=Path(tmp),parent=self.source.stem)
            try:
                log.advance(r,7)
                expected = pack(r)
                self.assertEqual(frame(r,{})['m']['web'],p.web_stats())
            finally:
                log.close()
            with closing(readonly(log.file)) as db:
                self.assertEqual(metadata(db)['food_web'],1)
                rows = [json.loads(row[0]) for row in db.execute('select events from steps order by t')]
                self.assertEqual(sum(len(row['links']) for row in rows),sum(p.web_stats()['meals']))
            replay = restore(log.file,77007)
            self.assertEqual(pack(replay),expected)
            replay.advance(2)
            clone = load(expected)
            clone.advance(2)
            self.assertEqual(pack(replay),pack(clone))


if __name__=='__main__':
    unittest.main()
