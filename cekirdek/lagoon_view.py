"""Local-only live viewer and offline replay exporter for Lagoon."""
import argparse
import csv
import base64
import copy
import gzip
import json
import random
import secrets
import sys
import webbrowser
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock
from pathlib import Path

import numpy as np
from lagoon import Lagoon, Settings
from lagoon_genome import decode
from tide import Tide, TideSettings, record_intake

ROOT = Path(__file__).resolve().parent
HTML = ROOT/'lagoon_ui.html'


def compact(obj):
    return json.dumps(obj, separators=(',', ':'), allow_nan=False,
                      default=lambda v: v.item() if isinstance(v,np.generic) else None)


def identity(a):
    g = a.genes
    return [int(a.type=='predator'), a.family, a.parent, a.generation, round(g.meat,3),
            round(g.storage,1), round(g.social,3), round(g.size,2), round(a.sight,1),
            round(a.fov), a.rays, len(a.brain.connections), round(a.memory,2), round(a.cruise,2)]


def snapshot(w, meta):
    creatures = []
    tide = isinstance(w,Tide)
    for a in w.prey+w.predators:
        if a.id not in meta:
            meta[a.id] = identity(a)
        creatures.append([a.id,round(float(a.x),2),round(float(a.y),2),round(float(a.angle),3),
                          round(float(a.speed),2),round(float(a.energy),1),round(float(a.gut),1),
                          round(float(a.reserve),1),round(a.size,2),a.age,*a.meals])
        if tide:
            diet, intake = record_intake(a, w.step)
            creatures[-1].extend([diet, *[round(v, 2) for v in intake]])
    events = [] if not tide else [e for e in reversed(w.encounters[-100:]) if e[0]==w.step]
    return dict(events=events,t=w.step, a=creatures, s=w.summary(), sun=round(w.abundance,3),
                p=[[round(x.x,2),round(x.y,2)] for x in w.plants],
                e=[[round(e.child.x,2),round(e.child.y,2),e.due-w.step,int(e.child.type=='predator')] for e in w.eggs],
                r=[[round(r.x,2),round(r.y,2),round(r.amount,1)] for r in w.scraps])


def comparison():
    """Embed the paired 12k benchmark separately from the selected recording."""
    data={}
    for prefix in ('tide-long','tide-no-hunts'):
        trials=ROOT.parent/'veri'/(prefix+'.csv')
        history=ROOT.parent/'veri'/(prefix+'-history.csv')
        if not trials.exists() or not history.exists():
            continue
        with trials.open(encoding='utf-8-sig') as file:
            for row in csv.DictReader(file):
                key=2 if prefix=='tide-no-hunts' else int(row['mutable'])
                data.setdefault(int(row['seed']),{})[key]=dict(
                    stop=int(row['step']),first=int(row['first_hunt'] or 0),
                    hunts=int(row['hunts']),pop=int(row['pop']),points=[])
        with history.open(encoding='utf-8-sig') as file:
            for row in csv.DictReader(file):
                key=2 if prefix=='tide-no-hunts' else int(row['mutable'])
                result=data[int(row['seed'])][key]
                result['points'].append([int(row['step']),int(row['pop'])])
    return {k:v for k,v in data.items() if 0 in v and 1 in v}


def export(seed, steps, interval, output, tide=False):
    if tide and interval!=1: raise ValueError("Use --interval 1 to retain hunt events")
    if steps<1 or interval<1: raise ValueError('steps / interval')
    w = Tide(seed) if tide else Lagoon(seed)
    meta = {}
    frames = [snapshot(w,meta)]
    for t in range(1,steps+1):
        w.update()
        if t%interval==0 or t==steps:
            frames.append(snapshot(w,meta))
    data = dict(seed=seed,settings=asdict(w.settings),meta=meta,frames=frames)
    if tide:
        data["comparison"]=comparison()
    b64 = base64.b64encode(gzip.compress(compact(data).encode(),compresslevel=4,mtime=0)).decode()
    output.write_text(HTML.read_text(encoding='utf-8-sig').replace('/*RECORDING*/null',f'"{b64}"'),encoding='utf-8')
    print(w.summary(),len(frames),output)


class Session:
    """One simulation per process. A bookmark also captures both mutation RNGs."""
    def __init__(self,seed,tide=False):
        self.model=Tide if tide else Lagoon
        self.options=TideSettings if tide else Settings
        self.world=self.model(seed)
        self.saved = None
        self.founder = None

    def command(self,data):
        op = data['op']
        if op in ('found','genome'):
            w=self.world
            a=next((p for p in w.prey+w.predators if p.id==data['id']),None)
            if a is None:
                raise ValueError('missing individual')
            if op=='genome':
                return dict(role="organism" if self.model is Tide else a.type, source_id=a.id,seed=w.seed,step=w.step,
                    genes=asdict(a.genes),speed=a.natal_speed,
                    traits={k:getattr(a,k) for k in ('rays','sight','fov','max_age','mutation_rate','memory','cruise','steering')},
                    brain=dict(nodes=a.brain.nodes,inputs=a.brain.input_size,outputs=a.brain.output_size,
                               edges=[[i,j,v] for (i,j),v in a.brain.connections.items()]))
            self.founder=copy.deepcopy(a)
            self.world=self.model(w.seed,w.settings)
            self.world.seed_line(self.founder)
        elif op=='restart':
            self.world=self.model(self.world.seed,self.world.settings)
            if self.founder:
                self.world.seed_line(self.founder)
        elif op=='new':
            seed=data['seed']
            if type(seed) is not int or not 0<=seed<2**32: raise ValueError('seed')
            source=decode(data['genome'],allow_organism=self.model is Tide) if 'genome' in data else None
            self.world = self.model(seed,self.options(**data['settings']))
            self.founder = source
            if source:
                self.world.seed_line(source)
        elif op=='tune':
            self.world.tune(**data['changes'])
        elif op=='bookmark':
            self.saved = (copy.deepcopy(self.world),self.founder,random.getstate(),np.random.get_state())
        elif op=='restore':
            if not self.saved: raise ValueError('empty')
            world,self.founder,prng,nrng=self.saved
            self.world=copy.deepcopy(world)
            random.setstate(prng)
            np.random.set_state(nrng)
        elif op=='run':
            steps=data['n']
            if type(steps) is not int or not 1<=steps<=100: raise ValueError('steps')
            for _ in range(steps):
                self.world.update()
        elif op!='state':
            raise ValueError('command')
        w=self.world
        meta={}
        frame=snapshot(w,meta)
        return dict(seed=w.seed,settings=asdict(w.settings),meta=meta,frame=frame,
                    founder=self.founder.id if self.founder else None,
                    saved=self.saved[0].step if self.saved else None)


class Viewer(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def reply(self,payload,kind):
        self.send_response(200)
        self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path!='/' or self.headers.get('Host') not in (f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}'):
            self.send_error(404)
            return
        page=HTML.read_text(encoding='utf-8-sig').replace('/*SESSION*/null',json.dumps(self.server.token))
        self.reply(page.encode(),'text/html')

    def do_POST(self):
        if self.path!='/sim' or self.headers.get('X-Lagoon')!=self.server.token:
            self.send_error(403)
            return
        try:
            n=int(self.headers.get('Content-Length',0))
            if not 0<n<=262144: raise ValueError()
            body=json.loads(self.rfile.read(n))
            with self.server.guard:
                result=self.server.session.command(body)
        except (TypeError,KeyError,ValueError,RecursionError):
            self.send_error(400)
            return
        self.reply(compact(result).encode(),'application/json')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--seed',type=int)
    p.add_argument('--tide',action='store_true')
    p.add_argument('--port',type=int,default=0)
    p.add_argument('--no-browser',action='store_true')
    p.add_argument('--export',type=Path)
    p.add_argument('--steps',type=int,default=3000)
    p.add_argument('--interval',type=int)
    args=p.parse_args()
    if args.seed is None: args.seed=87 if args.tide else 62
    if args.interval is None: args.interval=1 if args.tide else 2
    if args.export:
        export(args.seed,args.steps,args.interval,args.export,args.tide)
    else:
        with ThreadingHTTPServer(('127.0.0.1',args.port),Viewer) as server:
            server.guard=Lock()
            server.token=secrets.token_hex(20)
            server.session=Session(args.seed,args.tide)
            link=f'http://127.0.0.1:{server.server_port}/'
            print(link,'  Ctrl+C to stop',flush=True)
            if not args.no_browser:
                webbrowser.open(link)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
