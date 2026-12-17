import base64
from dataclasses import replace
import unittest
from unittest.mock import patch

from agents import Plant
from reef.model import Experiment, Bays
from reef.ocean import Atlas, W, H, DETAIL, MAPS, experiment
from reef.playback import Session, Run
from reef import genome


class AtlasTests(unittest.TestCase):
    def test_fields(self):
        for kwargs in [dict(terrain='unknown'), dict(map_seed=1.2), dict(map_seed=True),
                       dict(map_seed=-1), dict(currents=2.1), dict(currents=float('nan'))]:
            with self.assertRaises(ValueError):
                Experiment(**kwargs)

    def test_atlas_matches_shared_data(self):
        shapes = set()
        for terrain in MAPS:
            cfg = experiment(terrain)
            atlas = Atlas(cfg)
            public = atlas.public(cfg)
            self.assertEqual(len(base64.b64decode(public['relief'])), W*H*DETAIL**2)
            self.assertEqual(len(atlas.cells), W*H)
            self.assertTrue(min(public['area']) > 0)
            self.assertEqual(sum(public['area']), W*H)
            self.assertEqual(base64.b64decode(public['zone']), bytes(c[0] for c in atlas.cells))
            self.assertEqual(atlas.cells, Atlas(replace(cfg, seed=914)).cells)
            self.assertNotEqual(atlas.cells, Atlas(replace(cfg, map_seed=914)).cells)
            self.assertEqual(len(public['vents']), 5)
            shapes.add(public['zone'])
        self.assertEqual(len(shapes), 3)

    def test_same_start_and_no_obstacles(self):
        first = None
        for k in MAPS:
            run = Run(experiment(k))
            sea, = run.w.pools
            self.assertEqual((sea.width, sea.height), (W, H))
            self.assertFalse(sea.walls)
            self.assertFalse(sea.wall_grid.any())
            for x, y, _ in sea.atlas.vents:
                self.assertFalse(sea.is_on_wall(x, y, .5))
            self.assertEqual(run.w.serial, 116)
            start = [(a.x, a.y, a.angle, a.id) for a in run.w.animals]
            if first is None:
                first = start
            self.assertEqual(start, first)
            self.assertTrue(all(a.ancestry == int(a.x >= W/2) for a in sea.prey))
            self.assertEqual(len(set(a.id for a in sea.prey)), 116)
        self.assertEqual([p.width for p in Bays().pools], [60, 60])

    def test_seam_and_crossing(self):
        w = Bays(replace(experiment(), currents=0., contact=1))
        sea, = w.pools
        a, b = sea.prey[:2]
        a.x, a.y, b.x, b.y = W-.25, H-.25, .25, .25
        with patch('random.gauss', return_value=0.):
            c = sea.lay(a, b)
        self.assertEqual((c.x, c.y), (0., 0.))
        a.step_start = (W-.25, H-.25)
        a.x, a.y = .25, .25
        self.assertAlmostEqual(sea.food_distance_sq(a, Plant(0., 0.)), 0.)
        sea.environment(a)
        self.assertEqual((a.x, a.y), (.25, .25))
        w.update()
        self.assertEqual((w.mixes, w.moved), (0, 0))

    def test_currents_and_selection(self):
        sea, = Bays(experiment()).pools
        a = sea.prey[0]
        i = next(i for i, (z, u, v) in enumerate(sea.atlas.cells) if i % W == W-1 and u > 0)
        _, u, v = sea.atlas.cells[i]
        a.step_start = a.x, a.y = W-.0001, i//W+.25
        k = sea.tide()*.0016
        target = sea.environment(a)
        self.assertAlmostEqual(a.x, k*u-.0001)
        self.assertAlmostEqual(a.y, i//W+.25+k*v)
        self.assertEqual(target, sea.atlas.targets[sea.habitat(a)])
        self.assertEqual(Atlas(replace(experiment(), contrast=0.)).targets, [.5]*6)

    def test_food_and_hatches(self):
        run = Run(experiment())
        sea, = run.w.pools
        self.assertTrue(run.w.in_contact)
        run.advance(104)
        census = sea.census()['zones']
        self.assertEqual(sum(r['births'] for r in census), sea.births[0])
        self.assertGreater(sea.births[0], 0)
        for k, group in [('pop', sea.prey), ('plants', sea.plants), ('eggs', sea.eggs)]:
            self.assertEqual(sum(r[k] for r in census), len(group))
        self.assertTrue(all(r['arrivals'] > 0 for r in census))
        self.assertGreater(census[2]['plants']/sea.atlas.area[2], census[0]['plants']/sea.atlas.area[0])
        self.assertEqual((run.w.moved, run.w.mixes), (0, 0))

    def test_resume_and_custom_genome(self):
        cfg = replace(experiment('ridge'), map_seed=824, currents=1.4)
        profile = genome.pack(Bays().animals[0])
        profile['reef']['eco'] = [.72]*6
        run = Run(cfg, profile)
        self.assertTrue(all(a.ancestry == int(a.x >= W/2) for a in run.w.animals))
        self.assertAlmostEqual(run.w.animals[0].eco, .72)
        run.advance(47)
        snapshot = run.freeze()
        run.advance(58)
        resumed = Run.load(snapshot)
        resumed.advance(58)
        self.assertEqual(run.state(), resumed.state())
        self.assertEqual(run.w.pools[0].tally, resumed.w.pools[0].tally)
        self.assertEqual(run.w.pools[0].track, resumed.w.pools[0].track)

    def test_rolling_sample_window(self):
        s = Session(experiment())
        c = s.command
        initial = c(dict(op='state'))
        self.assertEqual(initial['track'][0][1], [a[:3] for a in initial['frames'][0]['pools'][0]['a']])
        x = c(dict(op='advance', n=60, version=initial['version'], serial=116, samples=1))
        self.assertEqual([t for t, _ in x['track']], [20, 40, 60])
        self.assertEqual(x['track'][-1][1], [a[:3] for a in x['frames'][0]['pools'][0]['a']])
        x = c(dict(op='advance', n=1, version=initial['version'], serial=x['serial'], samples=1))
        self.assertEqual(x['track'], [])
        sea, = s.run.w.pools
        for i in range(80, 421, 20):
            sea.step = i
            sea.observe()
        self.assertEqual([t for t, _ in sea.track], list(range(40,421,20)))

    def test_lightweight_delta(self):
        s = Session(experiment('delta'))
        initial = s.command({'op':'state'})
        self.assertIn('atlas', initial)
        follow = s.command(dict(op='advance', n=2, serial=116, samples=1, version=initial['version']))
        self.assertTrue(follow['delta'])
        self.assertNotIn('atlas', follow)
        self.assertIn('census', follow['frames'][0])
