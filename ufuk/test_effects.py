import random
import unittest
from .columns import pack, unpack
from .effects import ADDITIONS, compare


class Columns(unittest.TestCase):
    def test_roundtrip_of_mixed_rows(self):
        rng = random.Random(4)
        rows = [[i, rng.random(), round(rng.random(), 3), None if i % 3 else 'single',
                 dict(a=-i * 70000, **({'late': [i, [1.5, None]]} if i > 5 else {})),
                 [['bud', -i, 2] if j % 2 else ['eat', j, i, 3.25] for j in range(1 + i % 4)],
                 [[rng.randrange(9), rng.random()] for _ in range(i % 5)], i % 2 == 0, 2**40 + i] for i in range(60)]
        self.assertEqual(unpack(pack(rows, b'heat')), (rows, b'heat'))
        self.assertEqual(unpack(pack([])), ([], b''))
        self.assertEqual(str(unpack(pack([[0., -0.]]))[0]), '[[0.0, -0.0]]')


class Effects(unittest.TestCase):
    def test_direction_and_strength(self):
        def result(n, change):
            pairs = [(str(i), f'a{i}', f'b{i}') for i in range(n)]
            data = {f'a{i}': dict(main=100. + i) for i in range(n)} | {f'b{i}': dict(main=100. + i + change(i)) for i in range(n)}
            return compare(pairs, data)['main']
        self.assertEqual(result(14, lambda i: 10 + i)['verdict'], 'clear')
        self.assertEqual(result(2, lambda i: 10 + i)['verdict'], 'hint')
        self.assertEqual(result(14, lambda i: (-1)**i * (i + 1))['verdict'], 'open')
        same = result(14, lambda i: 0)
        self.assertEqual((same['verdict'], same['p']), ('same', None))
        down = result(14, lambda i: -10 - i)
        self.assertEqual((down['up'], down['down']), (0, 14))
        self.assertLess(down['percent'], 0)

    def test_pairs_are_archived_once(self):
        from .journal import ARCHIVES
        for title, *_, pairs in (a[:6] for a in ADDITIONS):
            names = [name for pair in pairs for name in pair[1:]]
            self.assertEqual(len(names), len(set(names)), title)
            for name in names:
                self.assertTrue((ARCHIVES / (name + '.sqlite')).is_file(), name)
