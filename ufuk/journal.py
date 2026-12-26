"""Append-only observations. A lossless starting checkpoint plus deterministic replay
can restore a particular step without a full seed/brain dump on every tick."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import math
import platform
import sqlite3
import struct
import subprocess
import sys
import uuid
import zlib
import numpy as np
import scipy
from .world import ROOT, load, pack
from reef.model import INCUBATION

BASE=ROOT.parent
LOCAL=ROOT/'journal'
ARCHIVES=BASE/'history'/'runs'
POSITION=struct.Struct('<IHHH')
DYNAMICS=struct.Struct('<I7dI')
VERSION=1


def utc():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(o):
    return json.dumps(o,ensure_ascii=False,allow_nan=False,separators=(',',':'),sort_keys=True)


def revision():
    try:
        return subprocess.check_output(['git','rev-parse','HEAD'],cwd=BASE,
                  stderr=subprocess.DEVNULL,timeout=5).decode().strip()
    except (OSError,subprocess.SubprocessError):
        return 'unversioned'


def source_hash():
    h=hashlib.sha256()
    for directory in (BASE,BASE/'cekirdek',BASE/'reef',BASE/'pelagic',BASE/'dallar',ROOT):
        for src in sorted(directory.glob('*.py')):
            h.update(src.relative_to(BASE).as_posix().encode())
            h.update(src.read_bytes())
    return h.hexdigest()


def positions(blob):
    return [(i,x/100,y/100,z/100) for i,x,y,z in POSITION.iter_unpack(zlib.decompress(blob))]


def observation(r,previous):
    w=r.w
    p,=w.pools
    t=w.step
    alive={a.id for a in p.prey}
    if p.step!=t or len(alive)!=len(p.prey) or len(alive)+len(p.eggs)>p.limit:
        raise ValueError(f'Population invariant failed at {t}')
    sampled=r.history[-1] if r.history[-1]['step']==t else {}
    events={}
    if previous is not None:
        hatched=sorted(alive-previous)
        dead=sorted(previous-alive)
        attempts=[]
        for attempt in reversed(w.attempts):
            if attempt[0]!=t:
                break
            attempts.append(attempt[1:])
        laid=[[e.child.id,e.child.parent,e.child.second_parent,e.due,e.child.generation]
              for e in p.eggs if e.due==t+INCUBATION]
        if hatched: events['hatched']=hatched
        if dead: events['dead']=dead
        if attempts: events['mates']=attempts[::-1]
        if laid: events['eggs']=laid
    if sampled:
        events['isolation']={k:sampled[k] for k in
            ('sizes','tries','yes','unique','expected','duration','flags','episodes','gap','core')}
    if p.fork['arm']=='V':
        counts=[0]*4
        for a in p.prey: counts[a.form]+=1
        events['forms']=counts
    if getattr(p,'brain_mode','plain')!='plain':
        from .memory import statistics
        events['neural']=statistics(p)
    deaths=p.tally['natural']
    if hasattr(p,'web_rng'):
        deaths+=p.hunts
        events['web']=p.web_stats()
        if 'wild' in p.fork:
            from .poses import record
            events['physics']=dict(p.physical)
            events['incidents']=p.incidents
            events['film']=record(p)
        events['links']=p.links
        events['inherit']=p.inherited
        if 'survey' in p.fork:
            # Stable from hatching. These labels never enter the mating rules.
            events['cohorts']=[[a.id,int(a.eco>=.5),a.form,a.generation]
                               for a in p.prey if previous is None or a.id not in previous]
    packet=bytearray(len(alive)*POSITION.size)
    exact=bytearray(len(alive)*DYNAMICS.size)
    for i,a in enumerate(p.prey):
        POSITION.pack_into(packet,i*POSITION.size,a.id,round(a.x*100),round(a.y*100),round(a.z*100))
        DYNAMICS.pack_into(exact,i*DYNAMICS.size,a.id,a.x,a.y,a.z,a.angle,a.vz,a.speed,a.energy,a.age)
    n=len(alive)
    row=(t,n,len(p.eggs),len(p.plants),p.peak[0],p.births[0],deaths,
         round(math.fsum(a.energy for a in p.prey)/n,6) if n else None,
         round(math.fsum(a.z for a in p.prey)/n,6) if n else None,
         len(p.seeds) if hasattr(p,'seeds') else None,p.tally['cap_steps'],p.tally['grazed'],
         p.counters.get('signals'),sampled.get('observed'),sampled.get('state'),encode(events))
    signature=hashlib.sha256(encode(row).encode()+exact+packet).digest()
    return alive,(*row,zlib.compress(packet,1),signature)


def readonly(file):
    con=sqlite3.connect(Path(file).resolve().as_uri()+'?mode=ro',uri=True)
    con.row_factory=sqlite3.Row
    return con


def metadata(con):
    return {k:json.loads(v) for k,v in con.execute('SELECT key,value FROM meta')}


class Journal:
    def __init__(self,r,*,directory=LOCAL,source=None,name=None,kind='live',origin=None,
                 version=None,parent=None):
        p=r.w.pools[0]
        arm=p.fork['arm']
        folder=Path(directory)
        folder.mkdir(parents=True,exist_ok=True)
        uid=name or f'{arm}-{r.w.step}-{uuid.uuid4().hex}'
        self.file=folder/(uid+'.sqlite')
        self.file.touch(exist_ok=False)
        self.db=sqlite3.connect(self.file,check_same_thread=False)
        self.db.executescript("""
          PRAGMA journal_mode=DELETE;
          PRAGMA synchronous=FULL;
          CREATE TABLE meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
          CREATE TABLE steps(t INTEGER PRIMARY KEY,pop INTEGER,eggs INTEGER,plants INTEGER,
            generation INTEGER,births INTEGER,deaths INTEGER,energy REAL,depth REAL,
            seedbank INTEGER,cap_steps INTEGER,grazed INTEGER,signals INTEGER,
            observed REAL,state TEXT,events TEXT,positions BLOB,digest BLOB);
          CREATE TABLE anchors(t INTEGER PRIMARY KEY,sha TEXT NOT NULL,content BLOB);
        """)
        raw=source if source is not None else pack(r)
        self.set(**dict(version=VERSION,run=uid,created=utc(),kind=kind,arm=arm,
            code=version or revision(),source_hash=source_hash(),python=sys.version.split()[0],
            numpy=np.__version__,scipy=scipy.__version__,platform=platform.system(),
            start=r.w.step,origin=origin,source_sha=sha(raw),parent=parent,
            brain_mode=getattr(p,'brain_mode','plain'),shape=p.fork['shape'],limit=p.limit,plant_limit=p.plant_limit,rounds=getattr(p,'rounds',3),
            seed=p.fork['seed'],cuda=hasattr(p,'vision_candidates'),status='open'))
        if hasattr(p,'web_rng'):
            from .foodweb import SEED
            self.set(food_web=1,web_seed=SEED,web_start=p.web_start)
        if 'survey' in p.fork:
            self.set(survey=p.fork['survey'],contrast=r.w.cfg.contrast)
            if 'web2' in p.fork:
                self.set(food_web=2,web2=p.fork['web2'])
                if 'web3' in p.fork:
                    self.set(food_web=3,web3=p.fork['web3'])
                    if 'future' in p.fork:
                        self.set(future=p.fork['future'])
                    if 'ecology' in p.fork:
                        self.set(food_web=4,ecology=p.fork['ecology'])
                        if 'camouflage' in p.fork:
                            self.set(camouflage=p.fork['camouflage'])
                        if 'balance' in p.fork:
                            self.set(food_web=5,balance=p.fork['balance'])
                            if 'wild' in p.fork:
                                self.set(wild=p.fork['wild'],founders=p.fork.get('founders'),camera=1)
        self.db.execute('INSERT INTO anchors VALUES (?,?,?)',(r.w.step,sha(raw),None if origin else raw))
        self.alive=None
        self.t=r.w.step-1
        self.record(r)
        self.db.commit()

    def set(self,**values):
        self.db.executemany('INSERT OR REPLACE INTO meta VALUES (?,?)',
                            [(k,encode(v)) for k,v in values.items()])

    def record(self,r):
        if r.w.step!=self.t+1:
            raise ValueError('Non-contiguous step')
        alive,row=observation(r,self.alive)
        self.db.execute('INSERT INTO steps VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',row)
        self.alive=alive
        self.t=r.w.step

    def advance(self,r,n,probe=False,durable=True):
        for index in range(n):
            if probe and index==n-1:
                from .neural import listen
                listen(r.w.pools[0])
            stopped=r.advance(1)=='extinct'
            if r.w.step!=self.t:
                self.record(r)
                if durable or self.t%50==0:
                    self.db.commit()
            if stopped:
                break
        self.db.commit()

    def anchor(self,r,raw=None):
        if r.w.step!=self.t:
            raise ValueError('Wrong checkpoint step')
        raw=raw if raw is not None else pack(r)
        self.db.execute('INSERT OR IGNORE INTO anchors VALUES (?,?,?)',(self.t,sha(raw),raw))
        self.db.commit()

    def close(self,status='closed',**extra):
        self.set(status=status,end=self.t,closed=utc(),**extra)
        self.db.commit()
        self.db.close()


def restore(file,step=None):
    """Return an independent world. Verify every replayed step against the journal."""
    con=readonly(file)
    try:
        info=metadata(con)
        if info['version']!=VERSION:
            raise ValueError('Incompatible journal')
        end=con.execute('SELECT max(t) FROM steps').fetchone()[0]
        step=end if step is None else step
        if not info['start']<=step<=end:
            raise ValueError('Step out of range')
        t,digest,raw=con.execute('SELECT * FROM anchors WHERE t<=? ORDER BY t DESC LIMIT 1',(step,)).fetchone()
        if raw is None:
            location=(BASE/info['origin']).resolve()
            if not location.is_relative_to(BASE.resolve()):
                raise ValueError('Invalid archive location')
            raw=location.read_bytes()
        if sha(raw)!=digest:
            raise ValueError('Corrupt checkpoint')
        r=load(raw)
        p=r.w.pools[0]
        if r.w.step!=t or p.fork['arm']!=info['arm'] or p.limit!=info['limit'] or p.rounds!=info.get('rounds',3):
            raise ValueError('Mismatched replay origin')
        if hasattr(p,'web_rng')!=bool(info.get('food_web')):
            raise ValueError('Food web mismatch')
        if getattr(p,'brain_mode','plain')!=info.get('brain_mode','plain'):
            raise ValueError('Brain model mismatch')
        previous={a.id for a in p.prey}
        for expected,signature in con.execute('SELECT t,digest FROM steps WHERE t>? AND t<=? ORDER BY t',(t,step)):
            r.advance(1)
            previous,row=observation(r,previous)
            if r.w.step!=expected or row[-1]!=signature:
                raise ValueError(f'Replay diverged at {expected}. Use code {info["code"]}.')
        if r.w.step!=step:
            raise ValueError('Missing recording')
        return r
    finally:
        con.close()


def find_run(name,local=LOCAL):
    for folder in (ARCHIVES,local):
        for file in folder.glob('*.sqlite'):
            if file.stem==name and file.is_file() and not file.is_symlink():
                return file
    raise ValueError('Unknown recording')
