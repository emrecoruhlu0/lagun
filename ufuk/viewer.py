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
from .neural import capture,listen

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
    (BASE/'Ufuk-3D.html').write_text(page(),encoding='utf8')


class Lab:
    def __init__(self,folder=SAVES,cuda=False):
        self.cuda=cuda
        self.known=set()
        self.folder=folder
        self.r=None
        self.rev=None
        self.paused={}

    def saves(self,arm):
        return sorted((f.name for f in self.folder.glob(arm+'-*.ufuk.gz')
                       if f.is_file() and not f.is_symlink()),reverse=True)

    @staticmethod
    def points(arm):
        return sorted(int(f.name.split('-')[1].split('.')[0])
                      for f in OUT.glob(f'{arm}-*.ufuk.gz')
                      if f.name.split('-')[1].split('.')[0].isdigit() and f!=save_path(arm,END if arm=="V" else START))

    def command(self,q):
        if not isinstance(q,dict):
            raise ValueError('request')
        arm=q.get('arm')
        op=q.get('op')
        if arm not in EXPERIMENTS:
            raise ValueError('arm')
        if self.r is not None and q.get('rev')!=self.rev and op!='open':
            raise ValueError('stale window')
        if op=='open':
            source=q.get('source','current')
            if self.r is not None:
                current=self.r.w.pools[0].fork['arm']
                self.paused[current]=pack(self.r)
            if source=='current':
                r=load(self.paused[arm]) if arm in self.paused else start(arm)
            elif source=='start':
                r=start(arm)
            elif source in self.saves(arm):
                r=load((self.folder/source).read_bytes())
            elif type(source) is int and source in self.points(arm):
                r=load(save_path(arm,source).read_bytes())
            else:
                raise ValueError('source')
            if r.w.pools[0].fork['arm']!=arm:
                raise ValueError('arm mismatch')
            self.rev=secrets.token_hex(12)
            self.known.clear()
            self.r=r
            if self.cuda and arm=='F2':
                from .vision import visible
                r.w.pools[0].vision_candidates=visible
            v=screen(r)
            v['saves']=self.saves(arm)
            v['points']=self.points(arm)
        else:
            if self.r is None or self.r.w.pools[0].fork['arm']!=arm:
                raise ValueError('world')
            r=self.r
            if op=='save':
                self.folder.mkdir(exist_ok=True,parents=True)
                name=f'{arm}-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+f'-{r.w.step}.ufuk.gz'
                store(self.folder/name,pack(r))
                return dict(saved=name,saves=self.saves(arm))
            if op!='step' or type(q.get('n')) is not int or not 1<=q['n']<=100:
                raise ValueError('operation')
            if q['n']>1:
                r.advance(q['n']-1)
            listen(r.w.pools[0])
            r.advance(1)
            v=dict(meta={},frames=[])
        v['rev']=self.rev
        f=frame(r,v['meta'])
        v['frames'].append(f)
        p=r.w.pools[0]
        graphs=dict.fromkeys(self.known)
        capture(p,f,graphs)
        v['networks']={k:g for k,g in graphs.items() if g is not None}
        self.known.update(v['networks'])
        v['cuda']=hasattr(p,'vision_candidates')
        return v


class Local(Handler):
    def do_GET(self):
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
            print(url,'  Ctrl+C ile durdur',flush=True)
            if not options.no_browser:
                webbrowser.open(url)
            try:
                http.serve_forever()
            except KeyboardInterrupt:
                pass
