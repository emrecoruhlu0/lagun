"""Offline synchronized replay or a local lab with independent, resumable A, F2, G and V worlds."""
import base64
from datetime import datetime
from http.server import ThreadingHTTPServer
import json
import secrets
import threading
import webbrowser

from pelagic.viewer import three, BASE
from reef.viewer import Handler
from reef.long_sea import store
from dallar.engine import screen
from .world import (ROOT, OUT, ARMS, START, END, fork as branch, load, pack, frame,
                    path as save_path, views as video_path)

from .fauna import begin as spawn
from .neural import capture
import random
from pathlib import Path
import numpy as np
from .journal import LOCAL,Journal,restore,find_run
from .world import configure_capacity,configure_rounds
from .memory import configure,gain

EXPERIMENTS=(*ARMS,'V')


def start(arm):
    return spawn() if arm=='V' else branch(arm)


SAVES = ROOT/'saves'


def page(token=None):
    def read(f):
        return f.read_text(encoding='utf8')
    html = read(ROOT/'index.html')
    lib = '\n'.join((three(),read(ROOT/'shelf.js'),read(ROOT/'scene.js')))
    data = {} if token else {k:base64.b64encode(video_path(k).read_bytes()).decode() for k in EXPERIMENTS}
    if not token:
        data.update({k+'-brain':base64.b64encode((OUT/f'{k}.brain.gz').read_bytes()).decode()
                     for k in ARMS})
    return (html.replace('/*STYLE*/',read(ROOT/'style.css'))
                .replace('/*LIB*/',lib)
                .replace('/*JS*/',read(ROOT/'neuro.js')+'\n'+read(ROOT/'view.js'))
                .replace('/*TOKEN*/null',json.dumps(token))
                .replace('/*ARCHIVE*/{}',json.dumps(data)))


def build():
    (BASE/'raporlar/Ufuk-3D.html').write_text(page(),encoding='utf8')


class Lab:
    def __init__(self,folder=SAVES,cuda=False):
        self.cuda=cuda
        self.known=set()
        self.folder=Path(folder)
        self.logs=LOCAL if self.folder==SAVES else self.folder/'journal'
        self.r=self.rev=self.log=None
        self.paused={}
        self.parent=None
        self.initial=None

    def close(self):
        if self.log is not None:
            self.log.close()
            self.log=None

    def saves(self,arm):
        return sorted((f.name for f in self.folder.glob(arm+'-*.ufuk.gz')
                       if f.is_file() and not f.is_symlink()),reverse=True)

    @staticmethod
    def points(arm):
        return sorted(int(f.name.split('-')[1].split('.')[0])
                      for f in OUT.glob(f'{arm}-*.ufuk.gz')
                      if f.name.split('-')[1].split('.')[0].isdigit() and f!=save_path(arm,END if arm=='V' else START))

    def open(self,q,arm):
        # Stage the change. A failed load must not consume either inherited RNG.
        source=q.get('source','current')
        limit=q.get('capacity')
        rounds=q.get('rounds')
        brain_mode=q.get('brainMode')
        old_rng=random.getstate(),np.random.get_state()
        held=self.paused.copy()
        if self.r is not None:
            current=self.r.w.pools[0].fork['arm']
            held[current]=(self.initial or pack(self.r),self.log.file.stem if self.log else self.parent)
        try:
            if source=='current' and arm in held:
                raw,parent=held[arm]
            elif source in ('current','start') or (type(source) is int and source in self.points(arm)):
                checkpoint=save_path(arm,source if type(source) is int else (END if arm=='V' else START))
                raw,parent=checkpoint.read_bytes(),checkpoint.name
            elif isinstance(source,str) and source in self.saves(arm):
                raw,parent=(self.folder/source).read_bytes(),source
            elif source=='history':
                name=q.get('run')
                step=q.get('at')
                if type(step) is not int or not isinstance(name,str):
                    raise ValueError('history')
                file=find_run(name,self.logs)
                raw,parent=pack(restore(file,step)),name
            else:
                raise ValueError('source')
            r=load(raw)
            p=r.w.pools[0]
            if p.fork['arm']!=arm:
                raise ValueError('arm mismatch')
            if limit is not None and (limit!=p.limit or type(limit) is not int):
                configure_capacity(p,limit)
                raw=None
            if rounds is not None and (rounds!=p.rounds or type(rounds) is not int):
                if getattr(p,'brain_mode','plain')=='inherit' and brain_mode in ('inherit',None):
                    raise ValueError('Cannot overwrite inherited rounds')
                configure_rounds(p,rounds)
                raw=None
            if brain_mode is not None and brain_mode!=getattr(p,'brain_mode','plain'):
                configure(p,brain_mode)
                raw=None
            if self.cuda and arm=='F2':
                from .vision import visible
                p.vision_candidates=visible
            v=screen(r)
            v['saves']=self.saves(arm)
            v['points']=self.points(arm)
            self.close()
        except Exception:
            random.setstate(old_rng[0])
            np.random.set_state(old_rng[1])
            raise
        self.initial,self.parent=raw,parent
        self.r,self.rev=r,secrets.token_hex(12)
        self.known.clear()
        held.pop(arm,None)
        self.paused=held
        return v

    def command(self,q):
        if not isinstance(q,dict):
            raise ValueError('request')
        arm=q.get('arm')
        op=q.get('op')
        if op in ('timeline','positions'):
            from .timeline import query
            return query(q,self.logs)
        if arm not in EXPERIMENTS:
            raise ValueError('arm')
        if self.r is not None and q.get('rev')!=self.rev and (op!='open' or 'capacity' in q or 'rounds' in q or 'brainMode' in q):
            raise ValueError('stale window')
        if op=='open':
            v=self.open(q,arm)
        else:
            if self.r is None or self.r.w.pools[0].fork['arm']!=arm:
                raise ValueError('world')
            r=self.r
            if op=='save':
                self.folder.mkdir(exist_ok=True,parents=True)
                name=f'{arm}-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+f'-{r.w.step}.ufuk.gz'
                raw=pack(r)
                store(self.folder/name,raw)
                if self.log:
                    self.log.anchor(r,raw)
                return dict(saved=name,saves=self.saves(arm))
            if op!='step' or type(q.get('n')) is not int or not 1<=q['n']<=100:
                raise ValueError('operation')
            if not self.log:
                self.log=Journal(r,directory=self.logs,parent=self.parent,source=self.initial)
                self.initial=None
            try:
                self.log.advance(r,q['n'],probe=True)
                if self.log.t//1000>(self.log.t-q['n'])//1000:
                    self.log.anchor(r)
            except Exception:
                # Stop on a failed disk write. Do not continue with unlogged state.
                self.r=None
                self.log.db.close()
                self.log=None
                raise
            v=dict(meta={},frames=[])
        r=self.r
        v['rev']=self.rev
        f=frame(r,v['meta'])
        v['frames'].append(f)
        p=r.w.pools[0]
        graphs=dict.fromkeys(self.known)
        capture(p,f,graphs)
        v['networks']={k:g for k,g in graphs.items() if g is not None}
        self.known.update(v['networks'])
        v['cuda']=hasattr(p,'vision_candidates')
        v['capacity']=p.limit
        v['rounds']=p.rounds
        v['brainMode']=getattr(p,'brain_mode','plain')
        v['traceGain']=gain(v['brainMode'])
        v['journal']=self.log.file.stem if self.log else None
        return v



class Local(Handler):
    def reply(self,*args,**kwargs):
        try:
            super().reply(*args,**kwargs)
        except (ConnectionAbortedError,ConnectionResetError,BrokenPipeError):
            # Timeline requests can be cancelled by navigation or closing the tab.
            self.close_connection=True

    def do_GET(self):
        reports={'/circuit':'Devre-80000.html','/pulse':'Atim-75500.html','/study':'Beyin-Deneyi.html','/evolution':'Evrim-75000.html'}
        if self.local() and self.path in reports and (BASE/'raporlar'/reports[self.path]).is_file():
            html=(BASE/'raporlar'/reports[self.path]).read_text(encoding='utf8')
            self.reply(html.replace('Gecmis.html','/history').replace('Beyin-Deneyi.html','/study').replace('Atim-75500.html','/pulse'),'text/html')
            return
        if self.local() and self.path=='/history':
            from .timeline import page as timeline
            self.reply(timeline(self.server.token,self.server.session.logs),'text/html')
            return
        if not self.local() or self.path!='/':
            self.send_error(404)
            return
        self.reply(page(self.server.token),'text/html')


def server(lab):
    http=ThreadingHTTPServer(('127.0.0.1',0),Local)
    http.lock=threading.Lock()
    http.token=secrets.token_urlsafe(32)
    http.session=lab
    return http


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--build',action='store_true')
    p.add_argument('--no-browser',action='store_true')
    p.add_argument('--cuda',action='store_true',help='Activate optional F2 CUDA vision')
    p.add_argument('--history',action='store_true')
    options=p.parse_args()
    if options.build:
        build()
    else:
        if options.cuda:
            from .vision import torch
            if not torch.cuda.is_available():
                p.error('CUDA kullanılamıyor')
        with server(Lab(cuda=options.cuda)) as http:
            url=f'http://127.0.0.1:{http.server_port}/'
            if options.history:
                url+='history'
            print(url,'  Ctrl+C ile durdur',flush=True)
            if not options.no_browser:
                webbrowser.open(url)
            try:
                http.serve_forever()
            except KeyboardInterrupt:
                pass
            finally:
                with http.lock:
                    http.session.close()
