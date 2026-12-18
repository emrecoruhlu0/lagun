"""Sexual inheritance for the digital organisms. No mating-type caste."""
from collections import deque
import math
import random

from agents import Prey
import config
from lagoon import Genes, prepare

LOCI = 6
TRAITS = ('natal_speed', 'sight', 'fov', 'memory', 'cruise', 'steering',
          'max_age', 'mutation_rate', 'width', 'size', 'meat', 'storage', 'social')
INVEST = 40.


def clip(v, lo=0., hi=1.):
    return min(hi, max(lo, v))


def mark_founder(a, side, width):
    a.second_parent = None
    a.ancestry = float(side)
    a.eco_loci = a.signal_loci = (.5,) * LOCI
    a.eco = a.signal = .5
    a.width = width
    a.contact_depth = 0
    a.kin = frozenset((a.id,))
    a.sources = 0
    a.links_b = 0
    # Founder node IDs have the same meaning in both bays. Unique labels
    # for future splits keep unrelated hidden units from accidentally aligning.
    b = a.brain
    a.innovations = {n: -n for n in b.nodes if n >= b.input_size + b.output_size}


def cross_network(a, b, child_id, rate):
    """Inherit topology from a and recombine homologous weights with b."""
    net = a.brain.copy()
    by_label = {v: k for k, v in b.innovations.items()}
    aligned = {i: i for i in range(a.rays)} if a.rays == b.rays else {}
    # Four internal senses and five actions have fixed semantic ordering.
    aligned.update((i, i - a.rays + b.rays)
                   for i in range(a.rays, net.input_size + net.output_size))
    for i, label in a.innovations.items():
        if label in by_label:
            aligned[i] = by_label[label]
    from_b = 0
    for key in net.connections:
        i, j = key
        mapped = aligned.get(i), aligned.get(j)
        if mapped in b.brain.connections and random.getrandbits(1):
            net.connections[key] = b.brain.connections[mapped]
            from_b += 1
    if rate > 0:
        net.mutate(rate=rate, sigma=config.MUTATION_SIGMA)
    tags = {i: a.innovations.get(i, child_id) for i in net.nodes
            if i >= net.input_size + net.output_size}
    rays = a.rays
    if random.random() < rate:
        rays = clip(a.rays + random.choice((-1, 1)), 2, 32)
        delta = rays - a.rays
        def shift(i):
            return i + delta if i >= a.rays else i
        net.connections = {(shift(i), shift(j)): w for (i, j), w in net.connections.items()
                           if not rays <= i < a.rays}
        net.nodes = list(range(rays)) + [shift(i) for i in net.nodes if i >= a.rays]
        net.input_size += delta
        tags = {shift(i): label for i, label in tags.items()}
    return net, tags, rays, from_b


def quantitative(left, right, rate):
    loci = []
    for x, y in zip(left, right):
        v = random.choice((x, y))
        if random.random() < rate:
            v = clip(random.gauss(v, .16))
        loci.append(v)
    return tuple(loci), sum(loci)/len(loci)


def offspring(a, b, child_id, x, y, contact, settings, *, size_rule=None):
    if a.id == b.id:
        raise ValueError('Two distinct parents required')
    # Independently assort scalar traits, ensuring both donors are represented.
    mask = random.randrange(1, (1 << len(TRAITS)) - 1)
    raw = {}
    for i, name in enumerate(TRAITS):
        parent = b if mask & (1 << i) else a
        raw[name] = getattr(parent if i < 9 else parent.genes, name)
    rate = raw['mutation_rate']
    if random.random() < rate:
        rate = clip(rate * random.uniform(.9, 1.1), .02, .35)

    def vary(name, lo, hi, sigma=None):
        v = raw[name]
        if random.random() < rate:
            v = v * random.uniform(.9, 1.1) if sigma is None else random.gauss(v, sigma)
        return clip(v, lo, hi)

    net, tags, rays, links = cross_network(a, b, child_id, rate)
    c = Prey(child_id, x, y, random.random()*math.tau, net,
             vary('max_age', 120, 20000), rate)
    c.innovations, c.rays, c.links_b = tags, rays, links
    c.max_speed = vary('natal_speed', .05, 3.)
    c.sight = vary('sight', .5, 25.)
    c.fov = vary('fov', 5., 360.)
    c.memory = vary('memory', 0., .95, .07)
    c.cruise = vary('cruise', 0., .9)
    c.steering = vary('steering', 0., 3.)
    c.width = vary('width', .045, .5, .016)
    c.eco_loci, c.eco = quantitative(a.eco_loci, b.eco_loci, rate)
    c.signal_loci, c.signal = quantitative(a.signal_loci, b.signal_loci, rate)
    genes = Genes(vary('size', *(size_rule or (.65, 1.55, .075))),
                  vary('meat', 0., 1., .07) if settings.diet_mutation else raw['meat'],
                  vary('storage', 8., 110., 6.), vary('social', 0., 1., .09))
    prepare(c, genes, a.family)
    c.size *= .62
    c.energy = INVEST * 2
    c.intake = deque()
    c.parent, c.second_parent = a.id, b.id
    c.kin = frozenset((a.id, b.id, child_id))
    c.generation = max(a.generation, b.generation) + 1
    c.contact_depth = 1 + min(a.contact_depth, b.contact_depth) if contact else 0
    c.ancestry = (a.ancestry + b.ancestry) / 2
    c.sources = mask
    return c
