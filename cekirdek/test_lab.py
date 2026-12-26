import unittest
import json
from pathlib import Path
import numpy as np
from habitat import LabWorld


BASE = json.loads((Path(__file__).resolve().parent.parent/'veri/base.json').read_text())


class LabTests(unittest.TestCase):
    def test_cross_plants(self):
        from agents import Plant
        for role in ('prey', 'predator'):
            w = LabWorld(BASE, 42)
            a = (w.prey if role == 'prey' else w.predators)[0]
            w.prey = [a] if role == 'prey' else []
            w.predators = [a] if role == 'predator' else []
            w.wall_grid[:] = False
            w.walls = []
            a.x, a.y, a.angle = 10, 10, 0
            w.plants = [Plant(10 + i/10, 10.1) for i in range(10)]
            w.cache_frame_data()
            self.assertFalse(w.cast_rays(a, a.fov, a.sight, a.rays).any())
            w.update_agents()
            w.check_collisions()
            energy = a.energy
            w.update_interactions()
            self.assertGreater(a.x, 10)
            self.assertAlmostEqual(a.y, 10)
            if role == 'prey':
                self.assertGreater(a.energy, energy)
            else:
                self.assertTrue(all(p.alive for p in w.plants))
            w.cache_frame_data()
            w.update_agents()
            self.assertGreater(a.x, 11)

    def test_food_crossed_mid_step(self):
        from agents import Plant
        w = LabWorld(BASE, 42)
        a = w.prey[0]
        w.predators, w.prey = [], [a]
        w.wall_grid[:] = False
        w.walls = []
        for start in (9, 59):
            a.x, a.y, a.angle = start, 10, 0
            a.max_speed = 3
            a.brain.forward = lambda inputs: [0, 1, 1, 0, 0]
            a.energy = 150
            mid = (start + 2.4) % w.width
            w.plants = [Plant(mid, 10), Plant(mid, 11.2)]
            w.cache_frame_data()
            w.update_agents()
            w.check_collisions()
            self.assertAlmostEqual(a.x, (start + 4.8) % w.width)
            before = a.energy
            w.update_interactions()
            self.assertFalse(w.plants[0].alive)
            self.assertTrue(w.plants[1].alive)
            self.assertGreater(a.energy, before)

    def test_food_visibility(self):
        from agents import Plant
        w = LabWorld(BASE, 42)
        a, b = w.predators[0], w.prey[0]
        w.predators, w.prey = [a], [b]
        w.wall_grid[:] = False
        w.walls = []
        a.x, a.y, a.angle = 10, 10, 0
        b.x, b.y, b.angle = 17, 10, np.pi
        w.plants = [Plant(12, 10)]
        w.cache_frame_data()
        self.assertGreater(w.cast_rays(a, 80, 9, 3)[1], 0)
        self.assertGreater(w.cast_rays(b, 160, 6, 5)[2], 0)

    def test_mutation(self):
        a = LabWorld(BASE, 42).prey[0]
        a.mutation_rate = 0.5
        counts = set()
        for i in range(100):
            child = a.reproduce(i+100)
            counts.add(child.rays)
            b = child.brain
            self.assertEqual(b.input_size, child.rays+4)
            self.assertEqual(len(b.forward(np.zeros(b.input_size))), 5)
            self.assertTrue(all(i in b.nodes and j in b.nodes and j >= b.input_size
                                for i,j in b.connections))
        self.assertEqual(counts, {4,5,6})

    def test_extinction(self):
        w = LabWorld(BASE, 42)
        w.prey.clear()
        w.update()
        self.assertFalse(w.prey)

    def test_grid_and_repeat(self):
        def trace(grid):
            w = LabWorld(BASE, 42)
            if not grid:
                w.visible_targets = lambda a, d: w.cached_targets
                w.near_plants = lambda a: w.plants
            for _ in range(80):
                w.update()
            return [(a.id, a.x, a.y, a.energy, a.rays, a.brain.connections)
                    for a in w.prey + w.predators], [(p.x,p.y) for p in w.plants]
        self.assertEqual(trace(True), trace(False))

    def test_view(self):
        import matplotlib
        matplotlib.use('Agg')
        from render import Renderer
        w = LabWorld(BASE, 42)
        w.update()
        view = Renderer(w)
        view.selected_agent = w.predators[0]
        state = np.random.get_state()
        for i in range(3):
            view.render(i,i,{})
        view.close()
        np.testing.assert_equal(state, np.random.get_state())


if __name__ == '__main__':
    unittest.main()
