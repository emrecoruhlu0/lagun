"""Optional contagious parasite of the main animals. A load per host, no bodies.

The load grows inside a host and drains its energy into the local detritus.
Nearby hosts can catch it, so crowding is what spreads it. A host can clear
the parasite and is then protected for a while. Nothing here kills directly:
a drained host dies through the ordinary energy rules. Eggs are not infected.
A separate random stream keeps every other draw unchanged. Once the last host
is clean the parasite is gone, there is no outside source.
"""
from collections import Counter
import random
from .defense import neighbors

START, SEEDED = 12, .3      # hosts infected at the beginning, and their load
REACH, CONTAGION = 6., .05  # distance, and chance per step at full load
GROWTH, DRAIN = .02, .10    # logistic growth, and energy per step at full load
CLEARANCE, IMMUNE = .004, 600


def arm(p, state, future=0):
    if state is None:
        rng = random.Random(f'{future}/parasite')
        p.parasite_rng = rng
        hosts = sorted(a.id for a in p.prey)
        p.parasites = {i: SEEDED for i in sorted(rng.sample(hosts, min(START, len(hosts))))}
        p.immune = {}
        p.parasite_counts = Counter()
    else:
        p.parasites = {i: load for i, load in state['hosts']}
        p.immune = {i: t for i, t in state['immune']}
        p.parasite_counts = Counter(state['counts'])
        p.parasite_rng = random.Random()
        version, seq, gauss = state['rng']
        p.parasite_rng.setstate((version, tuple(seq), gauss))
        if (len(p.parasites) != len(state['hosts']) or p.parasites.keys() & p.immune.keys()
                or not all(0 < load <= 1 for load in p.parasites.values())):
            raise ValueError('Invalid parasites')


def export(p):
    return dict(hosts=[list(x) for x in p.parasites.items()], immune=[list(x) for x in p.immune.items()],
                counts=dict(p.parasite_counts), rng=p.parasite_rng.getstate())


def stats(p):
    alive = [p.parasites[a.id] for a in p.prey if a.id in p.parasites]
    return dict(hosts=len(alive), load=round(sum(alive) / len(alive), 5) if alive else 0.,
                immune=sum(a.id in p.immune for a in p.prey), counts=dict(p.parasite_counts))


class Parasitized:
    """Mixed into Balanced. Called once per step after the small animals."""

    def update_parasites(self):
        rng, counts = self.parasite_rng, self.parasite_counts
        animals = {a.id: a for a in self.prey}
        # Hosts that died since the last step take their parasites with them.
        counts['died_infected'] += sum(i not in animals for i in self.parasites)
        loads = {i: load for i, load in self.parasites.items() if i in animals}
        self.immune = {i: t for i, t in self.immune.items() if i in animals and t > self.step}
        hosts = [animals[i] for i in loads]
        caught = {}
        near = neighbors(self.prey, hosts, self.box, REACH)
        for a in hosts:
            for b in near[a.id]:
                if b.id in loads or b.id in caught or b.id in self.immune:
                    continue
                if rng.random() < CONTAGION * loads[a.id]:
                    caught[b.id] = .05
                    counts['infected'] += 1
        for a in hosts:
            load = loads[a.id]
            # Leave a trace of energy, the ordinary metabolism decides on death.
            drain = max(0., min(DRAIN * load, a.energy - .01))
            a.energy -= drain
            self.recycle(a, drain)
            counts['drained'] += drain
            if rng.random() < CLEARANCE:
                del loads[a.id]
                self.immune[a.id] = self.step + IMMUNE
                counts['cleared'] += 1
            else:
                loads[a.id] = min(1., load + GROWTH * load * (1. - load))
        loads.update(caught)
        self.parasites = loads
