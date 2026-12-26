"""Return selected genomes to continuous reproduction without population rescue."""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from arena import Arena, SPEC, ROOT
from arena_eval import checkpoint
from habitat import LabWorld

class FreeWorld(Arena):
    manage_population=LabWorld.manage_population

    def __init__(self,gen,seed):
        super().__init__(SPEC,seed)
        for team,slots in zip(checkpoint(gen),(self.prey,self.predators)):
            for i,(a,b) in enumerate(zip(team,slots)):
                a.x,a.y,a.angle,a.energy,a.id=b.x,b.y,b.angle,b.energy,b.id
                a.age=a.speed=a.kills=a.generation=0
                a.brain.compile_edges()
                a.alive=True
                slots[i]=a
        self.cache_frame_data()

    def update_agents(self):
        for a in self.prey+self.predators:
            if getattr(a.brain, '_edges', None) is None:
                a.brain.compile_edges()
        super().update_agents()

    def cast_rays(self,a,*args):
        if not hasattr(a,'vision'):
            self.cache_frame_data()
        return a.vision

def simulate(job):
    gen,seed,steps,watch=job
    w=FreeWorld(gen,seed)
    history={k:[] for k in ('gen','pred_pop','prey_pop','plant_pop')}
    if watch:
        from render import Renderer,plt
        view=Renderer(w)
    peak=[0,0]
    for i in range(steps+1):
        if i: w.update()
        for k,g in enumerate((w.prey,w.predators)):
            peak[k]=max(peak[k],max((a.generation for a in g),default=0))
        if watch:
            for series,val in zip(history.values(),(i,len(w.predators),len(w.prey),len(w.plants))):
                series.append(val)
            if not plt.fignum_exists(view.fig.number): break
            if i%view.get_steps_per_frame()==0:
                view.render(i,i,history)
        if not w.prey or not w.predators: break
    if watch: view.close()
    return [gen,seed,i,len(w.prey),len(w.predators),*peak]

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--watch',action='store_true')
    parser.add_argument('--round',type=int,default=500)
    parser.add_argument('--seed',type=int,default=42)
    parser.add_argument('--steps',type=int,default=600)
    args=parser.parse_args()
    if args.watch:
        print(simulate((args.round,args.seed,args.steps,True)))
    else:
        with ProcessPoolExecutor(4) as pool,(ROOT/'free-test.csv').open('w',newline='') as f:
            out=csv.writer(f)
            out.writerow(['round','seed','steps','prey','pred','peak_prey_gen','peak_pred_gen'])
            for row in pool.map(simulate,[(g,s,args.steps,False) for g in (0,args.round) for s in range(args.seed,args.seed+4)]):
                print(row,flush=True)
                out.writerow(row)
