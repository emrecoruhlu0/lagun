import copy
import json
import unittest

from reef.genome import pack, parse
from reef.playback import Session, Run
from reef.model import Experiment


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.s = Session(Experiment())
        self.c = self.s.command

    def test_transfer_loci_and_brain_to_both_shores(self):
        g = self.c(dict(op='genome', id=1))
        g['reef']['eco'] = [0., .1, .2, .3, .4, .5]
        g['reef']['signal'] = [.85]*6
        g['reef']['width'] = .23
        g['traits']['memory'] = .63
        g['genes']['size'] = 1.18
        g['speed'] = 1.8
        g = json.loads(json.dumps(g))
        self.c(dict(op='new', config={'seed':101,'founder_energy':150.}, profile=g))
        w = self.s.run.w
        for a in w.animals:
            self.assertAlmostEqual(a.eco, .25)
            self.assertAlmostEqual(a.signal, .85)
            self.assertEqual(a.width, .23)
            self.assertEqual(a.memory, .63)
            self.assertEqual(a.energy, 150)
            self.assertEqual(a.natal_speed, 1.8)
            self.assertEqual(a.genes.size, 1.18)
            self.assertEqual(a.age, 0)
            self.assertEqual(a.family, a.id)
            self.assertEqual(pack(a)['brain'], g['brain'])
        self.assertIsNot(w.animals[0].brain, w.animals[-1].brain)
        self.s.run.advance(10)
        self.assertEqual(Run.load(self.s.run.freeze()).w.profile, g)

    def test_default_and_import_legacy(self):
        d = self.c(dict(op='genome'))
        d.pop('reef')
        d['role'] = 'prey'
        parsed = parse(d)
        self.assertEqual(parsed.eco_loci, (.5,)*6)
        self.assertEqual(self.c(dict(op='validate',profile=d))['role'], 'organism')
        self.c(dict(op='new', config={'width':.4}, profile=d))
        self.assertEqual(self.s.run.w.animals[0].width,.4)

    def test_invalid_profile_keeps_previous_world(self):
        self.s.run.advance(5)
        default = self.c(dict(op='genome'))
        for field, invalid in [('version',2), ('eco',[.5]), ('signal',[2.]*6), ('width',-2)]:
            bad = copy.deepcopy(default)
            bad['reef'][field] = invalid
            with self.assertRaises(ValueError):
                self.c(dict(op='new', config={}, profile=bad))
        bad = copy.deepcopy(default)
        bad['brain']['edges'][0][1]=0
        with self.assertRaises(ValueError):
            self.c(dict(op='validate',profile=bad))
        with self.assertRaises(ValueError):
            self.c(dict(op='genome',id=888))
        self.assertEqual(self.s.run.w.step,5)

    def test_export_an_unhatched_egg(self):
        p = self.s.run.w.pools[0]
        egg = p.lay(*p.prey[:2])
        data = self.c(dict(op='genome',id=egg.id))
        self.assertEqual(data['source_id'],egg.id)
        self.assertEqual(pack(parse(data)),data)
