"""Cumulative mobile food experiments. Stage 0 remains in web2."""
from .web2 import Web2, install as populate

# Each parent and daughter has half of the pre-division reserve.
# All budgets exceed the 18 units of each founder.
MATURITY = (9, 18, 14, 12)
DIVISION = (22., 27., 22., 21.)
STAGES = ('division',)


def install(pool, state=None, *, stage=None):
    if state is None:
        stage = len(STAGES) if stage is None else stage
        if type(stage) is not int or not 1 <= stage <= len(STAGES):
            raise ValueError('Invalid stage')
        populate(pool)
        pool.fork['web3'] = dict(rules=list(STAGES[:stage]), version=1)
    else:
        config = pool.fork['web3']
        stage = len(config['rules'])
        if not 1 <= stage <= len(STAGES) or config != dict(rules=list(STAGES[:stage]), version=1):
            raise ValueError('Unknown survival experiment')
        populate(pool, state)
    pool.__class__ = Web3
    pool.stage = stage
    return pool


class Web3(Web2):
    def can_split(self,b):
        return b.age >= MATURITY[b.kind] and b.energy >= DIVISION[b.kind]
