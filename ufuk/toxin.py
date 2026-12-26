"""Optional plant toxin whose carrier changes, and optional learned avoidance.

One of the three producers is toxic at a time. The carrier changes every PERIOD
steps, so what was good food becomes harmful and the other way round. Animals
see no label. A toxic meal costs more energy than it brings.

With 'taste' an animal that falls ill avoids that producer for a while: it no
longer steers to it and does not bite it. The memory fades, so it samples again
and notices when the producer has become safe. It belongs to one life, eggs
inherit nothing. Only the main animals are affected. Neither rule draws random
numbers, so every other stream stays the same until the first toxic meal.
"""
from collections import Counter

PERIOD, HARM = 400, 1.6         # steps per carrier, energy lost per energy gained
LESSON, FADE, REFUSE = .6, .997, .5


def carrier(step):
    return step // PERIOD % 3


def arm(p, state, future=0):
    if state is None:
        p.toxin_counts = Counter()
        p.aversions = {}
    else:
        p.toxin_counts = Counter(state['counts'])
        p.aversions = {i: list(row) for i, row in state['aversions']}
        if (len(p.aversions) != len(state['aversions']) or (not {'taste', 'path'} & p.rules and p.aversions)
                or not all(len(row) == 3 and all(0 <= v <= 1 for v in row) for row in p.aversions.values())):
            raise ValueError('Invalid aversions')


def export(p):
    return dict(counts=dict(p.toxin_counts), aversions=[[i, list(row)] for i, row in p.aversions.items()])


def stats(p):
    wary = [p.aversions[a.id] for a in p.prey if a.id in p.aversions]
    k = carrier(p.step)
    return dict(carrier=k, wary=[sum(row[j] > REFUSE for row in wary) for j in range(3)], counts=dict(p.toxin_counts))


class ToxicPlants:
    """Mixed into Balanced."""

    def averted(self, a, k):
        row = self.aversions.get(a.id)
        return row is not None and row[k] > REFUSE

    def ignored(self, a, plant):
        # Asked while an animal looks at the plants around it.
        return bool(self.aversions) and self.averted(a, plant.kind)

    def graze(self, a, ids):
        if a.id in self.aversions:
            kept = [i for i in ids if not self.averted(a, self.plants[i].kind)]
            self.toxin_counts['refused'] += len(ids) - len(kept)
            ids = kept
        super().graze(a, ids)

    def receive(self, a, k, raw, source, action, victim=0, level=1.):
        super().receive(a, k, raw, source, action, victim, level)
        if 'toxin' not in self.rules or k >= 3:
            return
        self.toxin_counts['meals'] += 1
        gain = self.links[-1][3]
        if k != carrier(self.step):
            if 'path' in self.rules:
                self.swallow(a, k, 1.)
            return
        # Leave a trace of energy, the ordinary metabolism decides on death.
        harm = max(0., min(HARM * gain, a.energy - .01))
        a.energy -= harm
        self.recycle(a, harm)
        self.toxin_counts['toxic'] += 1
        if 'path' in self.rules:
            self.swallow(a, k, (gain - harm) / gain if gain else 0.)
        if 'taste' in self.rules:
            row = self.aversions.setdefault(a.id, [0., 0., 0.])
            row[k] += LESSON * (1. - row[k])

    def fade_aversions(self):
        alive = {a.id for a in self.prey}
        self.aversions = {i: [v * FADE for v in row] for i, row in self.aversions.items()
                          if i in alive and max(row) > .01}
