"""Paired trials with identical founders, toggling only mutation of the diet gene."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from lagoon_trials import write
from tide import Tide, TideSettings

def run(job):
    seed,mutation,steps,hunting=job
    w=Tide(seed,TideSettings(diet_mutation=mutation,allow_hunts=hunting))
    samples=[]
    key=dict(seed=seed,mutable=int(mutation))
    late_hunts=0
    for i in range(steps+1):
        if i:
            w.update()
        if i==steps*3//4:
            late_hunts=w.hunts
        done=not w.population and not w.eggs
        if i%100==0 or done or i==steps:
            row=dict(**key,**w.summary())
            event=row.pop('first')
            row['first_hunt']=event[0] if event else None
            row['first_id']=event[1] if event else None
            row['first_gen']=event[3] if event else None
            row['first_gene']=event[4] if event else None
            samples.append(row)
        if done: break
    final=dict(samples[-1],late_hunts=w.hunts-late_hunts if w.step>=steps*3//4 else 0)
    return final,samples,[dict(**key,step=t,hunter=a,victim=b,generation=g,trait=r,family=f)
                          for t,a,b,g,r,f in w.encounters]

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--steps',type=int,default=3000)
    p.add_argument('--seeds',type=int,nargs='+',default=list(range(82,88)))
    p.add_argument('--out')
    p.add_argument('--no-hunts',action='store_true')
    p.add_argument('--workers',type=int,default=5)
    args=p.parse_args()
    if not args.out:
        args.out='tide-no-hunts' if args.no_hunts else 'tide-results'
    variants=[True] if args.no_hunts else [True,False]
    jobs=[(seed,mutation,args.steps,not args.no_hunts) for seed in args.seeds for mutation in variants]
    trials,history,encounters=[],[],[]
    with ProcessPoolExecutor(args.workers) as pool:
        for result,samples,events in pool.map(run,jobs):
            print(result['seed'],result['mutable'],result['first_hunt'],result['hunts'],result['pop'],result['max_trait'],flush=True)
            trials.append(result)
            history.extend(samples)
            encounters.extend(events)
    if args.no_hunts:
        for row in trials+history:
            row['allow_hunts']=0
    write(args.out+'.csv',trials)
    write(args.out+'-history.csv',history)
    if encounters:
        write(args.out+'-events.csv',encounters)
