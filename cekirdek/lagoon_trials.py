from lagoon import Lagoon, Settings
import csv, argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

def trial(job):
    seed,variant,steps = job
    options={'full':{}, 'no_flock':{'flocking':False}, 'no_carrion':{'carrion':False},
             'lush':{'richness':1.65}, 'sparse':{'richness':.65}}
    w=Lagoon(seed,Settings(**options[variant]))
    rows=[]
    late=w.summary()
    for step in range(steps+1):
        if step:
            w.update()
        if step==steps*3//4:
            late=w.summary()
        if step%100==0 or step==steps:
            rows.append(dict(seed=seed,variant=variant,**w.summary()))
        if not (w.prey or w.predators or w.eggs):
            if rows[-1]['step']!=step:
                rows.append(dict(seed=seed,variant=variant,**w.summary()))
            break
    summary=rows[-1].copy()
    for k in ('prey_births','hunter_births','hunts','scavenged'):
        summary['late_'+k]=summary[k]-late[k] if w.step>=steps*3//4 else 0
    return summary,rows

def write(path,rows):
    with Path(path).open('w',newline='',encoding='utf-8-sig') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]))
        out.writeheader()
        out.writerows(rows)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--steps',type=int,default=3000)
    p.add_argument('--seeds',type=int,nargs='+',default=[72,73,74,75])
    p.add_argument('--variants',nargs='+',default=['full','no_flock','no_carrion'])
    p.add_argument('--workers',type=int,default=4)
    p.add_argument('--out',default='lagoon-results')
    args=p.parse_args()
    if args.steps<1: p.error('steps must be positive')
    jobs=[(s,v,args.steps) for s in args.seeds for v in args.variants]
    summaries,history=[],[]
    with ProcessPoolExecutor(min(args.workers,len(jobs))) as pool:
        for row,series in pool.map(trial,jobs):
            print(*row.values(),flush=True)
            summaries.append(row)
            history.extend(series)
    write(args.out+'.csv',summaries)
    write(args.out+'-history.csv',history)
