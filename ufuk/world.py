"""Expand from original A/F2/G checkpoints without modifying any source data."""
import gzip
import hashlib
import json
from pathlib import Path
from dallar import engine
from pelagic.volume import seabed, D
from .geography import W,H,SEED,basin,LANDMARKS

ARMS=('A','F2','G')
START, END=54000,66000
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'runs'
SHIFT=(76,46)
FORMAT=1
DEFAULT_LIMIT=506
MAX_LIMIT=4096
ROUNDS=(3,6,12)


def configure_rounds(p,rounds):
    if type(rounds) is not int or rounds not in ROUNDS:
        raise ValueError('Invalid decision rounds')
    p.rounds=rounds
    for agent in p.prey+[e.child for e in p.eggs]:
        agent.brain.rounds=rounds


def configure_capacity(p,limit):
    # The v10 loader verifies the matched treatment against the saved limit.
    if 'ecology' in p.fork and p.fork['ecology'].get('main')!=limit:
        raise ValueError('Changing the capacity would invalidate this ecology checkpoint')
    if type(limit) is not int or not DEFAULT_LIMIT<=limit<=MAX_LIMIT:
        raise ValueError('Invalid experiment capacity')
    if len(p.prey)+len(p.eggs)>limit:
        raise ValueError('Cannot shrink below the current population, including eggs')
    p.limit=limit


def setup(p):
    p.dimensions=(W,H)
    p.width,p.height=p.dimensions
    p.box=(W,H,4*D)
    p.plant_limit=3752
    if p.fork.get('survey',{}).get('geography')=='straits-v1':
        from .straits import straits
        p.atlas=straits(p.lab.cfg.contrast)
    else:
        p.atlas=basin(p.lab.cfg.contrast)
    p.generate_obstacles()
    p.grid_cols,p.grid_rows=int(W/p.grid_cell_size)+1,int(H/p.grid_cell_size)+1


def source(arm):
    if arm not in ARMS:
        raise ValueError('Only A, F2 and G continue')
    return engine.save_path(arm,START)


def fork(arm):
    raw=source(arm).read_bytes()
    r=engine.load(raw)
    p,=r.w.pools
    if (p.step!=START or r.w.step!=START or p.arm!=arm or r.monitor.active
            or (p.width,p.height)!=(150,90)):
        raise ValueError('Unexpected origin')
    living=p.prey+[e.child for e in p.eggs]+p.scraps
    rel=[(a.z-.45)/(p.floor(a.x,a.y)-.9) for a in living]
    setup(p)
    p.bed=seabed(p.atlas)
    dx,dy=SHIFT
    for a,f in zip(living,rel,strict=True):
        a.x+=dx
        a.y+=dy
        a.z=p.bound(a,.45+f*(p.floor(a.x,a.y)-.9))
    for b in p.plants:
        b.x+=dx
        b.y+=dy
        p.anchor(b)
        if arm=='F2':
            p.prepare(b)
    if arm=='F2':
        for seed in p.seeds:
            seed[2]+=dx
            seed[3]+=dy
    p.odor={(x+dx//2,y+dy//2,z):value for (x,y,z),value in p.odor.items()}
    p.fork=dict(arm=arm,step=START,digest=hashlib.sha256(raw).hexdigest(),
                pop=len(p.prey),eggs=len(p.eggs),plants=len(p.plants),serial=r.w.serial,
                births=p.births[0],gen=p.peak[0],tally=dict(p.tally),episodes=r.monitor.episodes,
                counters=dict(p.counters),seedbank=len(getattr(p,'seeds',())),
                seed=SEED,shape=[W,H,D])
    return r


def brain_format(mode):
    from .spikes import MODES, STAGES
    return 5 if mode in STAGES else 4 if mode in MODES else 3


def pack(r):
    # Keep the old decoder from silently reading large coordinates into a small sea.
    obj=json.loads(gzip.decompress(engine.pack(r)))
    limit=r.w.pools[0].limit
    if limit!=DEFAULT_LIMIT:
        obj['capacity']=limit
    del obj['schema']
    rounds=getattr(r.w.pools[0],'rounds',3)
    # Old readers must not silently resume a 6/12-pass world with 3 passes.
    obj['ufuk']=FORMAT if rounds==3 else 2
    if getattr(r.w.pools[0],'brain_mode','plain')!='plain':
        from .memory import encode
        obj['ufuk']=brain_format(r.w.pools[0].brain_mode)
        obj['neural']=encode(r.w.pools[0])
    if hasattr(r.w.pools[0],'web_rng'):
        obj['web']=r.w.pools[0].export_web()
        obj['ufuk']=6
        if 'survey' in r.w.pools[0].fork:
            from .straits import scalar_types
            obj['web_types']=scalar_types(r.w.pools[0])
            obj['ufuk']=7
            if 'web2' in r.w.pools[0].fork:
                obj['ufuk']=9 if 'web3' in r.w.pools[0].fork else 8
                obj['layers']=r.w.pools[0].export_layers()
                if 'ecology' in r.w.pools[0].fork:
                    obj['ufuk']=11 if 'balance' in r.w.pools[0].fork else 10
    if 'wild' in r.w.pools[0].fork:
        obj['ufuk']=12
        obj['wild']=r.w.pools[0].export_wild()
    if rounds!=3:
        obj['rounds']=rounds
    return gzip.compress(json.dumps(obj,allow_nan=False,separators=(',',':')).encode(),3,mtime=0)


def load(blob):
    obj=json.loads(gzip.decompress(blob))
    version=obj.pop('ufuk',None)
    rounds=obj.pop('rounds',3)
    neural=obj.pop('neural',None)
    expected = FORMAT if rounds==3 else 2
    if neural is not None:
        expected = brain_format(neural['mode'])
    web=obj.pop('web',None)
    if web is not None:
        expected=6
    survey=obj['fork'].get('survey')
    if survey is not None:
        from .straits import STRAITS, ORIGINAL
        if web is None or survey.get('geography') not in (STRAITS,ORIGINAL):
            raise ValueError('Unknown survey geography')
        types=obj.pop('web_types')
        expected=7
    if 'web2' in obj['fork']:
        if survey is None or 'layers' not in obj:
            raise ValueError('Missing food web layers')
        expected=8
        layers=obj.pop('layers')
    if 'web3' in obj['fork']:
        if expected!=8:
            raise ValueError('Missing parent food web')
        expected=9
    if 'ecology' in obj['fork']:
        if expected!=9:
            raise ValueError('Missing ecology parent')
        expected=10
    if 'balance' in obj['fork']:
        if expected!=10:
            raise ValueError('Missing defence parent')
        expected=11
    if 'wild' in obj['fork']:
        if expected!=11 or 'wild' not in obj:
            raise ValueError('Missing physical state')
        expected=12
        wild=obj.pop('wild')
    if (version!=expected or obj['fork']['seed']!=SEED or
            obj['fork']['shape']!=[W,H,D] or obj['fork']['arm'] not in (*ARMS,'V')):
        raise ValueError('Wrong ocean checkpoint')
    capacity=obj.pop('capacity',DEFAULT_LIMIT)
    variant=obj['fork']['arm']=='V'
    if variant:
        obj['fork']['arm']='A'
    obj['schema']=engine.VERSION
    raw=gzip.compress(json.dumps(obj,separators=(',',':')).encode(),1)
    r=engine.load(raw,configure=setup)
    configure_capacity(r.w.pools[0],capacity)
    configure_rounds(r.w.pools[0],rounds)
    if neural is not None:
        from .memory import decode
        decode(r.w.pools[0],neural)
    if variant:
        from .fauna import install
        p=install(r.w.pools[0])
        p.fork['arm']='V'
    if web is not None:
        from .foodweb import install as web_install
        web_install(r.w.pools[0],web)
        if survey is not None:
            from .straits import restore_types
            pool=r.w.pools[0]
            if survey['geography']==STRAITS and pool.bed!=pool.atlas.bed:
                raise ValueError('Mismatched seabed')
            restore_types(pool,types)
            if version in (11,12):
                from .balance import install
                install(pool,state=layers)
                if version==12:
                    from .wild import install as resume
                    resume(pool,state=wild)
            elif version==10:
                from .ecology import install
                install(pool,state=layers)
            elif version==9:
                from .web3 import install
                install(pool,layers)
            elif version==8:
                from .web2 import install
                install(pool,layers)
    return r


def extra(p,m):
    for k in ('signals','gold','blue','listeners','approach','avoid','recognized','lessons',
              'fed_after','care','transmissions','sprouts','expired'):
        if k in m:
            m[k]-=p.fork['counters'].get(k,0)
    for metric,counters in (('released',['seeds']),('transfer',['given']),('guarded',['blocked']),('contacts',['attempts']),
                            ('withered',['senescent','starved'])):
        if metric in m:
            m[metric]=round(m[metric]-sum(p.fork['counters'].get(k,0) for k in counters),4)
    dx,dy=SHIFT
    m['outside']=sum(not (dx<=a.x<dx+150 and dy<=a.y<dy+90) for a in p.prey)
    m['occupied']=len({(int(a.x//15),int(a.y//15)) for a in p.prey})
    landmarks=getattr(p.atlas,'landmarks',LANDMARKS)
    m['sites']=[sum(1 for a in p.prey if (a.x-x)**2+(a.y-y)**2<22**2) for _,x,y in landmarks]
    return m


def frame(r,meta):
    f=engine.frame(r,meta)
    p,=r.w.pools
    if p.fork['arm']=='V':
        from .fauna import decorate
        decorate(p,f,meta)
    m=extra(p,f['m'])
    if hasattr(p,'web_rng'):
        m['web']=p.web_stats()
        m['lost']+=p.hunts
        for row,b in zip(f['b'],p.plants,strict=True):
            row[3]=b.kind
    h=r.history[-1]
    m.update(flags=h['flags'],core=h['core'],adults=h['sizes'])
    return f


def path(arm,t):
    return OUT/f'{arm}-{t}.ufuk.gz'


def views(arm):
    return OUT/f'{arm}.view.gz'

