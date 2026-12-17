"""Follow both arms past the candidate signal at 30,000, retaining the baseline."""
from concurrent.futures import ProcessPoolExecutor
from reef.trials import priority
from .experiment import ARMS, STOP, run

EXTENDED = 45000
RECHECK = 39000
INTERIM = 36000

if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=2,initializer=priority) as workers:
        for begin,end in ((STOP,INTERIM),(INTERIM,RECHECK),(RECHECK,EXTENDED)):
            list(workers.map(run,[('ridge',arm,end,begin) for arm in ARMS]))
