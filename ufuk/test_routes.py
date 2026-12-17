import unittest
from .routes import possible


class Routes(unittest.TestCase):
    def test_timing(self):
        # sensor 0, output 1, three hidden nodes in a chain
        network=[1,1,list(range(5)),[(0,2,1),(2,3,-2),(3,4,1),(4,1,.2),(2,1,0)]]
        self.assertEqual(possible(network),set())
        self.assertEqual(possible(network,4),{2,3,4})
        network[3].append((3,1,1))
        self.assertEqual(possible(network),{2,3})

    def test_clamped_input_and_cycle(self):
        network=[1,1,list(range(5)),[(0,1,1),(1,2,1),(2,1,1),(0,3,1),(3,0,1),(4,1,1),(4,4,1)]]
        self.assertEqual(possible(network),{2})
        self.assertEqual(possible(network,2),set())

    def test_input_specific_influence(self):
        from .routes import influence
        graph=[1,1,[0,1,2,3],[(0,2,1),(2,1,-1),(0,3,1),(3,1,0)]]
        self.assertIsNone(influence(graph,None))
        self.assertEqual(influence(graph,[0]),{})
        self.assertEqual(set(influence(graph,[1])),{2})
        self.assertEqual(graph[3][1],(2,1,-1))
