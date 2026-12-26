"""Direct the camera from recorded positions and confirmed journal events."""
import argparse
import base64
import json
from .journal import BASE,ROOT,restore
from .overhead import OUTPUT,TEMP,ORIGIN,catalog,scan,unpack,encoder,frames,FPS
from .viewer import three

PAGE=BASE/'raporlar/Belgesel.html'
MOVIE=OUTPUT/'Bogazlar.mp4'


def nearby(x,y,center):
    return (x-center[0])**2+(y-center[1])**2<35**2


def shot(chain,origin,t,key,actor,partner,title,first,after,*,before=16,tail=7,radius=12,az=.3,el=.58,ally=None):
    lo=max(0,t-before)
    hi=min(chain[-1][1],t+tail)
    raw=[unpack(row) for row in scan(chain,lo,hi)]
    return frame_shot(raw,ORIGIN[origin],t,key,actor,partner,title,first,after,radius,az,el,ally)


def frame_shot(raw,origin,t,key,actor,partner,title,first,after,radius,az,el,ally):
    """Validate a cut and retain the local neighbourhood for its 3D camera."""
    event=raw[t-raw[0]['m']['t']]['events']
    if key in ('ambush','pursuit','pack'):
        assert any(x[:3]==[actor,5,partner] and x[4]==key for x in event['links'])
        if ally is not None:
            assert any(x[:3]==[ally,5,partner] and x[4]=='pack' for x in event['links'])
    elif key=='wound':
        assert any(x[0]=='wound' and x[1]==actor and partner in x[2] for x in event['incidents'])
    elif key=='hatch':
        assert actor in event['hatched']
    elif key=='last':
        assert actor in event['dead'] and not raw[-1]['a'] and not raw[-1]['e']
    elif key in ('snap','raid'):
        assert any(x[0]==actor and x[2]==partner and x[4]==key for x in event['links'])
    elif key=='meal':
        assert any(x[0]==actor and x[1]<3 for x in event['links'])
    elif key not in ('start','census'):
        raise ValueError(key)
    focus=[]
    for f in raw:
        a=next((v for v in f['a'] if v[0]==actor),None)
        center=a or next((v for v in f['e'] if v[0]==actor),None)
        if center is None and not focus:
            raise ValueError('Actor missing before event')
        focus.append(center[1:4] if center else focus[-1])
        # The animal is removed at the end of a fatal contact. Use its
        # recorded final pose for interpolation into the contact instant.
        f['contact']=[]
        for inc in f['events'].get('incidents',()):
            if inc[0]=='kill':
                _,victim,_,x,y,z,angle,size,form=inc
                f['contact'].append([victim,round(100*x),round(100*y),round(100*z),
                                     round(100*angle),0,round(100*size),0,0,0,0,0,form])
        f['n']=len(f['a'])
        del f['events']
        x,y,z=focus[-1]
        c=x/100,y/100
        for name,scale in [('a',100),('b',10),('e',100),('s',10),('micro',100)]:
            i=int(name in ('a','e'))
            f[name]=[q for q in f[name] if nearby(q[i]/scale,q[i+1]/scale,c)]
    return dict(origin=origin,t=t,key=key,actor=actor,partner=partner,ally=ally,title=title,
                first=first,after=after,frames=raw,focus=focus,radius=radius,az=az,el=el)


def early():
    fresh=catalog('fresh')
    return [
        shot(fresh,'fresh',0,'start',4,0,'Yirmi kurucu',
             'Boğazlar Denizi, iki farklı başlangıca ev sahipliği yapıyor.',
             'Yeni genlerle başlayan yirmi yetişkin ilk kez aynı suya bırakılıyor.',
             before=0,tail=9,radius=29,az=-.4,el=1.16),
        shot(fresh,'fresh',18,'ambush',4,2,'İlk pusu',
             'Turuncu vatoz yön değiştiriyor. 4 numaralı balon balığıyla yolları kesişiyor.',
             '18. adımda 4 numara, 2 numaralı vatozu pusuda yakaladı.',
             before=12,tail=6,radius=11.4,az=2.7,el=.64),
        shot(fresh,'fresh',49,'wound',19,7,'Roller değişiyor',
             '47. adımda 19 numara kovalıyor, 7 numara uzaklaşıyor.',
             'İki adım sonra 7 numara saldırdı. 19 numaranın yara düzeyi %28.',
             before=10,tail=1,radius=10.6,az=-1.35,el=.65),
        shot(fresh,'fresh',2955,'last',5,0,'Son yüzücü',
             'Son kurucu 5 numara. Ana grupta üreyebileceği başka bir canlı kalmadı.',
             '2.955. adımda ana soy tükendi. Küçük canlılar ve bitkiler kaldı.',
             before=22,tail=0,radius=12.4,az=1.8,el=.95)]


def later(chain):
    def take(t,key,actor,partner,title,first,after,**kw):
        return shot(chain,'evolved',t,key,actor,partner,title,first,after,**kw)
    events=[]
    for row in scan(chain,1,min(1000,chain[-1][1])):
        e=json.loads(row['events'])
        if e.get('hatched') or any(x[1]==5 for x in e['links']):
            events.append((row['t'],e))
    t,e=next((i,e) for i,e in events if e.get('hatched'))
    a=e['hatched'][0]
    shots=[take(t,'hatch',a,0,'Diğer başlangıç',
        'Aynı konumlarda bu kez 200.000. adımdan gelen sinir ağları ve genler var.',
        f'{t}. adımda {a} numaralı yavru yumurtadan çıktı.',
        before=10,tail=12,radius=10.8,az=.6,el=1.)]
    for t,e in events:
        hits=[x for x in e['links'] if x[1]==5]
        if not hits:
            continue
        a,_,b,gain,mode,_=hits[0]
        window=list(scan(chain,t-13,t+6))
        if not all(any(c[0]==a for c in unpack(row)['a']) for row in window):
            continue
        shots.append(take(t,mode,a,b,'Av mesafesinde',
            f'Kamera {a} numarayı izliyor. Turuncu renkteki {b} numara av mesafesine giriyor.',
            f'{t}. adımda av gerçekleşti. {a} numara {gain:.1f} birim besin kazandı.'.replace(f'{gain:.1f}',f'{gain:.1f}'.replace('.',',')),
            before=13,tail=6,radius=13.,az=-.9,el=.85))
        break
    if chain[-1][1]>=1311:
        mark=1305
        ev=json.loads(next(scan(chain,mark,mark))['events'])
        hits=[x for x in ev['links'] if x[4]=='pack']
        if len(hits)==2 and hits[0][2]==hits[1][2]:
            a,_,b,gain,_,_=hits[0]
            ally=hits[1][0]
            assert hits[1][3]==gain
            share=f'{gain:.2f}'.replace('.',',')
            shots.append(take(mark,'pack',a,b,'Aynı avın peşinde',
                f'{a} ve {ally} numaralı iki vatoz, aynı avın yakınında yüzüyor.',
                f'{b} numaralı avı birlikte yakaladılar. İkisi de {share} birim besin kazandı.',
                before=13,tail=6,radius=19.,az=1.24,el=1.18,ally=ally))
    for mark in sorted({2955,28335,49005,chain[-1][1]}):
        if mark==49005 and chain[-1][1]>=49011:
            shots.append(take(mark,'pack',100436,101452,'Farklı biçimler, ortak av',
                'Turkuaz vatoz ile mor şerit, aynı vatoza yaklaşıyor.',
                'Aynı avdan vatoz 28,52 birim, şerit 26,81 birim besin aldı.',
                before=12,tail=6,radius=18.5,az=-.55,el=1.23,ally=101415))
            continue
        if mark<2955 or mark>chain[-1][1] or (mark!=2955 and mark<5000):
            continue
        row=next(scan(chain,mark,mark))
        f=unpack(row)
        if not f['a']:
            continue
        sample=[unpack(r) for r in scan(chain,mark-18,mark)]
        throughout=set.intersection(*({v[0] for v in x['a']} for x in sample))
        # Avoid a cut across the map boundary during a tracking shot.
        throughout={i for i in throughout if all(1200<v[1]<28800 and 1200<v[2]<16800
                    for frame in sample for v in frame['a'] if v[0]==i)}
        if not throughout:
            continue
        a=max((v for v in f['a'] if v[0] in throughout),key=lambda v:(v[13],v[7]))
        caption=('Diğer dünyada son yüzücünün kaybolduğu adımdayız.' if mark==2955 else
                 f'Kamera {a[13]}. nesilden {a[0]} numaralı canlıyı izliyor.')
        title={2955:'İki ayrı yol',28335:'Sayının en aza indiği an'}.get(mark,'Kuşaklar sonra')
        if mark==28335:
            caption='Yeni genler kolu tükendikten sonraki en küçük topluluğu izliyoruz.'
        if mark==50000:
            caption=f'En ileri nesil 187. Takip ettiğimiz {a[0]} numara {a[13]}. nesilden.'
        shots.append(take(mark,'census',a[0],0,title,caption,
            f"{mark:,}. adımda {row['pop']} canlı ve {row['eggs']} yumurta var.".replace(',','.'),
            before=18,tail=0,radius=17.,el=1.08,az=1.9))
    return shots


def build(scenes):
    r=restore(catalog('fresh')[0][2],0)
    p=r.w.pools[0]
    data=dict(terrain=dict(bed=p.bed,atlas=p.atlas.public(r.w.cfg)),scenes=scenes)
    code='\n'.join([three(),(ROOT/'shelf.js').read_text('utf8'),(ROOT/'scene.js').read_text('utf8')])
    page=(ROOT/'documentary.html').read_text('utf8').replace('/*LIB*/',code)
    page=page.replace('/*DATA*/null',json.dumps(data,separators=(',',':'),ensure_ascii=False))
    from .remote_film import available
    if available('Devralinan-soy.mp4'):
        page=page.replace('<!--EVOLVED-->','<a href="../Filmler/Devralinan-soy.mp4" target="_blank" rel="noopener">200.000 soyu · Tüm adımlar ↗</a>')
    PAGE.write_bytes(('\n'.join(line.rstrip() for line in page.splitlines())+'\n').encode())


def movie(preview=False):
    from playwright.sync_api import sync_playwright
    OUTPUT.mkdir(exist_ok=True)
    tmp=TEMP/'doc.partial.mp4'
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11'])
        page=browser.new_page(viewport=dict(width=1920,height=1080))
        page.on('pageerror',lambda err:print(err,flush=True))
        page.goto(PAGE.as_uri()+'?film=1',timeout=90000)
        count=page.evaluate('scenes.length')
        if preview:
            for i in range(count):
                page.evaluate('i=>picture(i,.58)',i)
                page.screenshot(path=str(TEMP/f'scene{i}.png'))
            browser.close()
            return
        proc=encoder(tmp,jpeg=True)
        length=8*FPS
        try:
            for i in range(count):
                for j in range(length):
                    data=page.evaluate('([i,t])=>picture(i,t,true)',[i,j/(length-1)])
                    proc.stdin.write(base64.b64decode(data))
                print(i+1,'/',count,flush=True)
        finally:
            proc.stdin.close()
            proc.wait()
            browser.close()
    if proc.returncode or frames(tmp)!=count*length:
        raise ValueError('Documentary incomplete')
    tmp.replace(MOVIE)


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--preview',action='store_true')
    ap.add_argument('--fresh-only',action='store_true')
    args=ap.parse_args()
    scenes=early()
    if not args.fresh_only:
        scenes+=later(catalog('evolved'))
    build(scenes)
    movie(args.preview)
