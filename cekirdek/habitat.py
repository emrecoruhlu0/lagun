"""CPU experiments. One world per worker process."""
import math
import random
from collections import defaultdict
import numpy as np
import config
from world import World
from agents import Prey, Predator

LIMITS = dict(max_speed=(0.05, 3), sight=(0.5, 25), fov=(5, 360), rays=(2, 32))
OUTPUTS = ['turn', 'move', 'jump', 'scent', 'sound']


def configure(a, spec):
    limits = dict(LIMITS, memory=(0, 0.95), max_age=(1, 1000000), mutation_rate=(0.01, 0.5),
                  energy=(1, config.ENERGY_MAX))
    for key, value in spec.items():
        if key in ('count', 'brain'):
            continue
        if key not in limits or not limits[key][0] <= value <= limits[key][1]:
            raise ValueError(f'Invalid trait {key}={value}')
        if key == 'rays' and type(value) is not int:
            raise ValueError('rays must be an integer')
        setattr(a, key, value)
    b = a.brain
    inputs = [f'r{i}' for i in range(a.rays)] + ['speed', 'energy', 'smell', 'hearing']
    b.input_size = len(inputs)
    if 'brain' not in spec:
        b.__init__(len(inputs), len(OUTPUTS))
        return
    links = spec['brain']
    hidden = sorted({n for src, dst, w in links for n in (src, dst) if n.startswith('h_')})
    names = inputs + OUTPUTS + hidden
    b.nodes = list(range(len(names)))
    b.connections = {}
    for src, dst, weight in links:
        if dst in inputs or not math.isfinite(weight):
            raise ValueError(f'Invalid link {src} -> {dst}')
        b.connections[names.index(src), names.index(dst)] = weight


def inherit(parent, child):
    child.generation = parent.generation + 1
    for key, (low, high) in LIMITS.items():
        value = getattr(parent, key)
        if random.random() < child.mutation_rate:
            if key == 'rays':
                value += random.choice([-1, 1])
            else:
                value *= random.uniform(0.9, 1.1)
        setattr(child, key, max(low, min(high, value)))
    if hasattr(parent, 'memory'):
        child.memory = parent.memory
        if random.random() < child.mutation_rate:
            child.memory = min(.95, max(0, child.memory + random.uniform(-.12,.12)))
    if hasattr(parent, 'cruise'):
        for key, limit in [('cruise', .9), ('steering', 3.)]:
            value = getattr(parent, key)
            if random.random() < child.mutation_rate:
                value *= random.uniform(.85, 1.15)
            setattr(child, key, min(limit, value))
    delta = child.rays - parent.rays
    if delta:
        # Preserve indices of internal senses, outputs and hidden neurons relative to rays.
        b = child.brain
        def shift(i):
            return i + delta if i >= parent.rays else i
        b.connections = {(shift(i), shift(j)): w for (i, j), w in b.connections.items()
                         if not child.rays <= i < parent.rays}
        b.nodes = list(range(child.rays)) + [shift(i) for i in b.nodes if i >= parent.rays]
        b.input_size += delta


class LabWorld(World):
    experiment = True
    cell = 5

    def __init__(self, scenario, seed):
        self.scenario = scenario
        random.seed(seed)
        np.random.seed(seed)
        config.USE_GPU = False
        config.PHEROMONE_GRID_SCALE = 3
        config.PLANT_MAX_POPULATION = scenario.get('plant_cap', 250)
        config.MAX_POPULATION_CAP = scenario.get('cap', 120)
        config.PLANT_POPULATION_START = scenario.get('plants', 40)
        if not 0 <= config.PLANT_POPULATION_START <= config.PLANT_MAX_POPULATION:
            raise ValueError('Invalid plant count')
        if set(scenario) - {'walls', 'plant_cap', 'plants', 'cap', 'prey', 'predator'}:
            raise ValueError('Unknown scenario field')
        super().__init__()

    def generate_obstacles(self):
        if self.scenario.get('walls', True):
            return super().generate_obstacles()
        self.walls = []
        self.block_size = config.MAZE_BLOCK_SIZE
        self.rows = int(self.height / self.block_size)
        self.cols = int(self.width / self.block_size)
        self.wall_grid = np.zeros((self.rows, self.cols), dtype=bool)

    def spawn_agents(self):
        self.next_id_counter = 0
        for cls, key, group in [(Predator, 'predator', self.predators), (Prey, 'prey', self.prey)]:
            spec = self.scenario[key]
            if not 0 <= spec['count'] <= config.MAX_POPULATION_CAP:
                raise ValueError('Invalid population')
            for _ in range(spec['count']):
                for attempt in range(1000):
                    x, y = random.random()*self.width, random.random()*self.height
                    if not self.is_on_wall(x, y, 0.6):
                        break
                else:
                    raise ValueError('No space for founder')
                self.next_id_counter += 1
                a = cls(self.next_id_counter, x, y, random.random()*math.tau)
                configure(a, spec)
                a.generation = 0
                a.times_caught = 0
                group.append(a)

    def update_agents(self):
        agents = self.predators + self.prey
        old = [(a.x, a.y) for a in agents]
        super().update_agents()
        for a, (x, y) in zip(agents, old):
            a.step_start = (x, y)
            if self.is_on_wall(a.x, a.y, 0.4):
                a.x, a.y, a.speed = x, y, 0.0
            a.x %= self.width
            a.y %= self.height

    def cache_frame_data(self):
        super().cache_frame_data()
        # float32 cannot distinguish adjacent Python object addresses.
        # Represent each wall cell separately, including long merged walls.
        if not hasattr(self, 'wall_targets'):
            y, x = np.nonzero(self.wall_grid)
            self.wall_targets = np.column_stack(((x+.5)*self.block_size, (y+.5)*self.block_size,
                                                 np.full(len(x), self.block_size/2),
                                                 np.full(len(x), 2), np.zeros(len(x))))
        mobile = len(self.prey) + len(self.predators) + len(self.plants)
        self.cached_targets = np.vstack((self.cached_targets[:mobile], self.wall_targets))
        for i, agent in enumerate(self.predators + self.prey):
            self.cached_targets[i, 4] = id(agent)
        self.buckets = defaultdict(list)
        self.food = defaultdict(list)
        for i, (x, y, *_) in enumerate(self.cached_targets):
            self.buckets[int(x//self.cell), int(y//self.cell)].append(i)
        for p in self.plants:
            self.food[int(p.x//self.cell), int(p.y//self.cell)].append(p)

    def nearby(self, grid, a, radius):
        size = self.cell
        for i in range(math.floor((a.x-radius)/size), math.floor((a.x+radius)/size)+1):
            for j in range(math.floor((a.y-radius)/size), math.floor((a.y+radius)/size)+1):
                yield from grid.get((i % (self.width//size), j % (self.height//size)), ())

    def near_plants(self, a):
        length2, _, _ = self.get_distance_vector(a.x, a.y, *getattr(a, 'step_start', (a.x, a.y)))
        return self.nearby(self.food, a, 1 + math.sqrt(length2))

    def food_distance_sq(self, a, plant):
        # Project onto the actual step, using the shortest wrapped displacement.
        length2, dx, dy = self.get_distance_vector(a.x, a.y, *getattr(a, 'step_start', (a.x, a.y)))
        d2, px, py = self.get_distance_vector(a.x, a.y, plant.x, plant.y)
        if not length2:
            return d2
        t = min(1, max(0, (px*dx + py*dy) / length2))
        return (px-t*dx)**2 + (py-t*dy)**2

    def visible_targets(self, a, distance):
        return self.cached_targets[sorted(self.nearby(self.buckets, a, math.hypot(distance, 4)))]
