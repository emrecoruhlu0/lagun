"""One minute, from the 2D founders to the 200,000th step of the Straits arm."""
import argparse
import base64
from contextlib import closing
import gzip
import json
from pathlib import Path
import subprocess

from .journal import BASE, ROOT, ARCHIVES, readonly, positions
from .minute_events import WORK, extract
from .prologue import parent_frames
from .viewer import three
from .overhead import OUTPUT, FPS, frames

TITLE = 'Iki-yuz-bin-adim'
SILENT = WORK / 'picture.mp4'


def payload(name, tag):
    text = (BASE/'raporlar'/(name+'.html')).read_text('utf8')
    return json.JSONDecoder().raw_decode(text,text.index(tag)+len(tag))[0]


def compressed(name, key, tag='recordings='):
    return json.loads(gzip.decompress(base64.b64decode(payload(name,tag)[key])))


def terrain(o):
    return dict(atlas=o['atlas'],bed=o['bed'])


def clip(o,first,last):
    source = o['frames']
    if isinstance(source,dict):
        source = list(source.values())
    part = []
    for f in source:
        t = f['m']['t']
        if first<=t<=last:
            part.append(dict(m=dict(t=t,forms=bool(f['m'].get('forms')),web=bool(f['m'].get('web'))),
                             **{k:f[k] for k in ('a','b','s','e')}))
    if [x['m']['t'] for x in part]!=list(range(first,last+1)):
        raise ValueError('3D shots require consecutive real frames')
    return part


def contact(part,hit,pose):
    # The last pose before removal is only an interpolation endpoint.
    f=next(x for x in part if x['m']['t']==hit)
    f['target']=[pose.get('victim',pose.get('id')),*[round(v*100) for v in pose['xyz']],
                 round(pose['angle']*100),0,round(pose['size']*100)]


def samples(names,ticks):
    """Read actual overhead positions without fabricating headings at sparse times."""
    images={}
    for name in names:
        with closing(readonly(ARCHIVES/(name+'.sqlite'))) as db:
            lo,hi=db.execute('SELECT min(t),max(t) FROM steps').fetchone()
            for t in ticks:
                if not lo<=t<=hi:
                    continue
                r=db.execute('SELECT pop,positions FROM steps WHERE t=?',(t,)).fetchone()
                xy=[[round(100*x),round(100*y)] for _,x,y,z in positions(r[1])]
                assert len(xy)==r[0]
                images[t]=[t,xy]
    return [images[t] for t in ticks]


def runs(pattern):
    return sorted(f.stem for f in ARCHIVES.glob(pattern+'-*.sqlite'))


def collect():
    ridge=payload('Takimada','DATA=')['maps']['ridge']
    initial=json.loads(gzip.decompress(base64.b64decode(ridge)))
    niches=compressed('Nisler','ridge','const payload=')['niche']['frames']
    flat=[[f['t'],[a[1:5] for a in f['pools'][0]['a']]] for f in initial['frames']
          if f['t']%100==0 and f['t']<6000]
    flat.extend([f['t'],[a[:4] for a in f['a']]] for f in niches)
    ocean=compressed('Okyanus-3D','ridge-niche')
    assert len(flat[0][1])==116 and len(flat[-1][1])==465
    assert sorted(flat[-1][1])==sorted([a[1],a[2],a[4],a[6]] for a in ocean['frames'][0]['a'])
    iso={f['m']['t']:f['m'] for f in ocean['frames'] if f['m']['t']%100==0}
    assert iso[36400]['state']=='split' and iso[38100]['state']!='split'
    out=dict(flat=flat,old=terrain(ocean),oldMeta=ocean['meta'],
             entry=clip(ocean,18000,18080),depth=clip(ocean,36301,36400),
             isolation=[[t,round(100*iso[t]['observed'],3)] for t in range(34500,45001,100)])
    out['oldMap']=[[t,[a[1:3] for a in f['a']]] for f in ocean['frames']
                   if (t:=f['m']['t']) in range(36400,45001,100)]
    branch=compressed('Dallar-3D','A')
    out['oldMap'].extend([t,[a[1:3] for a in f['a']]] for f in branch['frames']
                         if (t:=f['m']['t']) in range(45100,54001,100))
    del initial,niches,ocean,branch
    fork=json.loads(gzip.decompress((ROOT/'runs'/'V.view.gz').read_bytes()))
    out.update(horizon=terrain(fork),shapes=clip(fork,68930,69000),shapesMeta=fork['meta'])
    del fork
    out['mids']=samples(runs('A-5*000')+['A-60000-63000','A-63000-66000','V-66000-69000'],
                        range(54000,69000,500))
    hunts=payload('Av-Anlari','const data=')
    pack=hunts['shots']['77618']
    assert len(pack['meals'])==2 and all(v[2]==14522 and v[4]=='pack' for v in pack['meals'])
    out.update(pack=clip(hunts,77609,77621),packMeta=hunts['meta'])
    contact(out['pack'],77618,pack)
    out['webMap']=samples(runs('V-Web'),range(78000,100001,500))
    out['newMap']=samples(runs('V-Straits')+runs('V-Web3-Straits'),range(100000,151001,500))
    if not (WORK/'family.json.gz').exists():
        extract()
    family=json.loads(gzip.decompress((WORK/'family.json.gz').read_bytes()))
    out.update(straits=family['terrain'],familyMeta=family['meta'],
               birth=clip(family,151000,151016),hunt=clip(family,151119,151138),
               child=clip(family,151370,151390))
    contact(out['hunt'],151132,family['contact'])
    pop={}
    for name in runs('V-Bal4-Straits'):
        with closing(readonly(ARCHIVES/(name+'.sqlite'))) as db:
            pop.update(db.execute('select t,pop from steps'))
    assert len(pop)==40001 and max(pop,key=pop.get)==178232 and min(pop,key=pop.get)==181157
    marks=[178232,181157,181672,200000]
    assert [pop[t] for t in marks]==[474,67,356,172]
    out['pop']=[[t,pop[t]] for t in sorted(set(range(160000,200001,10))|set(marks))]
    out['lastMap']=samples(runs('V-Bal4-Straits'),sorted(set(range(160000,200001,100))|set(marks)))
    parent=parent_frames()
    out['ending']=clip({'frames':parent},199940,200000)
    out['endMeta']={a[0]:{12:a[12]} for f in parent for a in f['a']}
    with closing(readonly(ARCHIVES/'V-Bal4-Straits-198000-200000.sqlite')) as db:
        row=db.execute('select generation,pop,eggs from steps where t=200000').fetchone()
        assert tuple(row)==(333,172,1)
    (WORK/'footage.json').write_text(json.dumps(out,separators=(',',':')),encoding='utf8')
    print('Source samples',[(k,len(v)) for k,v in out.items() if type(v)==list],flush=True)


def video(preview):
    from playwright.sync_api import sync_playwright
    lib='\n'.join([three(),(ROOT/'shelf.js').read_text('utf8'),(ROOT/'scene.js').read_text('utf8')])
    html='''<!doctype html><meta charset="utf-8"><style>body{margin:0}canvas{width:1920px;height:1080px}
    #sea{position:absolute;left:-2100px}#pin{display:none}</style>
    <canvas id="sea"></canvas><div id="pin"></div><canvas id="screen" width="1920" height="1080"></canvas>'''
    page=WORK/'minute.html'
    page.write_text(html+'<script>'+lib+'</script><script>const src='+
                    (WORK/'footage.json').read_text('utf8')+'\n'+(ROOT/'minute.js').read_text('utf8')+
                    '</script>',encoding='utf8')
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11'])
        tab=browser.new_page(viewport=dict(width=1920,height=1080))
        errors=[]
        tab.on('pageerror',lambda e:errors.append(str(e)))
        tab.goto(page.as_uri(),timeout=90000)
        if errors:
            raise ValueError(errors)
        if preview:
            for t in [.9,3,5.3,7.4,9.5,11,13,15,16.3,19.5,21.4,22.5,24.9,26,28.4,29.35,
                      30.7,31.7,33.2,35.7,36.7,38.6,40.1,41.5,42.3,43.9,45.8,47,49.4,51.3,52.8,54,56,58.5]:
                (WORK/f'p{t}.jpg').write_bytes(base64.b64decode(tab.evaluate('drawMinute',t)))
        else:
            temp=WORK/'video.partial.mp4'
            proc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','image2pipe','-vcodec','mjpeg',
                '-framerate',str(FPS),'-i','pipe:0','-an','-vf','scale=in_range=full:out_range=limited,format=yuv420p',
                '-c:v','libx264','-threads','5','-preset','veryfast','-crf','16','-color_range','tv',str(temp)],
                stdin=subprocess.PIPE)
            try:
                for j in range(FPS*60):
                    proc.stdin.write(base64.b64decode(tab.evaluate('drawMinute',j/FPS)))
                    if j%300==0:
                        print(j//FPS,'s',flush=True)
            finally:
                proc.stdin.close()
                proc.wait()
            if proc.returncode or frames(temp)!=60*FPS:
                raise ValueError('Incomplete film')
            temp.replace(SILENT)
        browser.close()
        if errors:
            raise ValueError(errors)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--collect',action='store_true')
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    WORK.mkdir(exist_ok=True,parents=True)
    if args.collect:
        collect()
    else:
        video(args.preview)
