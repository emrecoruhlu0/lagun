"""Sensitivity of the delta niche run to starting depth alone."""
from concurrent.futures import ProcessPoolExecutor
from reef.trials import priority, atomic
from reef.long_sea import store
from .branch import lift, metrics, freeze, OUT
from .experiment import STOP, archive


def repeat(placement):
    r = lift('delta','niche',placement)
    name = f'delta-niche-repeat{placement}'
    rows = [metrics(r)]
    while r.w.step<STOP:
        result = r.advance(100)
        rows.append(metrics(r))
        if r.w.step%500==0 or result:
            atomic(OUT/(name+'.json'),rows)
            print(name,r.w.step,rows[-1]['pop'],rows[-1]['gen'],flush=True)
        if result:
            break
    store(archive(name,r.w.step),freeze(r))


if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=2,initializer=priority) as workers:
        list(workers.map(repeat,[1,2]))
