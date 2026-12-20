"""Long documentary. Reuse the exact overhead timebase at each 2D / 3D cut."""
import argparse
import base64
import io
import json
from contextlib import closing
from dataclasses import dataclass
from .documentary import frame_shot, three
from .founders import source
from .journal import ROOT, readonly, restore
from .overhead import (TEMP, FPS, ORIGIN, catalog, scan, unpack, background,
                       render_pose, encoder, frames)
from .prologue import parent_frames

WORK = TEMP / 'dive'
LABELS = dict(ORIGIN, parent='Ata dünyası')


@dataclass(frozen=True)
class Cut:
    origin: str
    t: int
    key: str
    actor: int
    partner: int
    title: str
    lead: str
    result: str
    before: int = 40
    tail: int = 28
    radius: float = 14
    az: float = .7
    el: float = .8
    ally: int = 0
    seconds: int = 24
    middle: str = ''

    @property
    def lo(self):
        return self.t - self.before

    @property
    def hi(self):
        return self.t + self.tail


CUTS = [
    Cut('parent',200000,'census',66359,0,'Bir soyun eşiğinde',
        '329. nesilden bir vatoz izliyoruz. Kimlik numarası 66359.',
        '172 canlıdan 20 yetişkin yeni deneye seçildi. Bu vatoz da aralarında.',
        60,0,15,-1.1,.69,seconds=26, middle='Bu denizde iki yüz bininci adıma yaklaşıyoruz.'),
    Cut('fresh',18,'ambush',4,2,'İlk pusu',
        'Önce aynı denize yeni genlerle doğan 20 kurucu bırakılıyor. Sayaç sıfırlandı.',
        'Balon balığı 4, turuncu vatozu yakaladı. Bu koldaki ilk büyük av.',
        18,10,11,2.7,.66, middle='Balon balığının önünden bir vatoz geçiyor. İki yüzücü aynı derinliğe yaklaşıyor.'),
    Cut('fresh',49,'wound',19,7,'Roller değişiyor',
        'Kalabalığın içindeki iki şeridi izliyoruz. Turkuaz olan 19 numara.',
        '7 numara geri döndü. Yaralanan 19 numaranın yara düzeyi %28.',
        18,1,11,-1.35,.69,seconds=21, middle='47. adımda 19 numara, 7 numaranın peşine düşüyor.'),
    Cut('fresh',2955,'last',5,0,'Son yüzücü',
        'Beş yavru yumurtadan çıktı. Şimdi ana grupta tek bir kurucu kaldı.',
        '5 numara da kayboldu. Geriye küçük canlılar ve bitkiler kaldı.',
        48,0,11.8,1.8,.86, middle='Bir eş bulması artık mümkün değil. Bekleyen yumurta da yok.'),
    Cut('evolved',69,'hatch',66908,0,'Aynı denizde ikinci başlangıç',
        '200.000. adımdan seçilen 20 vatozla deney sıfırdan başladı.',
        '69. adımda ilk yavru çıktı. 66908 numara birinci nesilden.',
        16,35,11,.65,.89, middle='İlk çıkan yavrunun yumurtasını izliyoruz. İçindeki yavrunun kimliği şimdiden belli.'),
    Cut('evolved',290,'ambush',66359,66911,'Tanıdık bir vatoz',
        'Açılışta gördüğümüz 66359 geri döndü. Yaşı ve nesil sayacı yenilendi.',
        '66359, pusuda 66911 numaralı avı yakaladı.',
        radius=13,az=-.9,el=.78, middle='Turuncu yüzücüyle yolları kesişmek üzere.'),
    Cut('evolved',1305,'pack',67555,67141,'İlk ortak av',
        'Turkuaz ve mor iki vatozu izleyin. Aralarındaki mesafe daralıyor.',
        'Avı paylaştılar. İki vatozun her biri 26,52 birim besin aldı.',
        radius=18.5,az=1.24,el=1.12,ally=67341,seconds=28,
        middle='İkisinin de hedefi aynı canlı. Turuncu yüzücünün numarası 67141.'),
    Cut('evolved',2955,'census',69376,0,'İki ayrı yol',
        'Yeni genlerle başlayan son yüzücünün kaybolduğu ana dönüyoruz.',
        'Bu kolda aynı adımda 113 canlı var. En ileri kuşak 12. nesil.',
        radius=15,az=1.9,el=.82, middle='Burada 12. nesilden bir vatoz yüzüyor.'),
    Cut('evolved',6510,'pursuit',70720,71491,'Balon balığının takibi',
        'Başlangıçtaki 20 kurucunun tamamı vatozdu. Şimdi bir balon balığını izliyoruz.',
        '70720 numara takibi tamamladı. Avdan 20,74 birim besin kazandı.',
        radius=13,az=-1.3,el=.85, middle='15. nesilden bu avcı, 71491 numaraya yaklaşıyor.'),
    Cut('evolved',10958,'raid',73484,74494,'Beş adımlık bir ömür',
        '74450 numaralı şeridin yakınına bir avcı geliyor.',
        '73484 yumurtayı yedi. Yavrunun çıkmasına 11 adım kalmıştı.',
        radius=14.8,az=-.45,el=.95,ally=74450,seconds=28,
        middle='10.953. adımda 74494 numaralı yumurta bırakılıyor. Beyaz küreyi izleyin.'),
    Cut('evolved',15230,'wound',76289,77523,'Kaçış',
        '76289 numaralı şerit, 41. nesilden. Turuncu yüzücü yaklaşıyor.',
        'Şerit yaralandı. Yara göstergesi %23, yine de yüzmeyi sürdürüyor.',
        radius=14,az=1.87,el=.8, middle='Avcı ile şeridin yolları kesişmek üzere.'),
    Cut('evolved',19101,'snap',79455,-83032,'Küçük avlar',
        'Bu kez 60. nesilden bir şeridin peşindeyiz.',
        'Şerit küçük bir canlı yakaladı. Kazancı 25,77 birim.',
        radius=10.3,az=.12,el=.89, middle='Suyun üst katmanındaki küçük canlılar da bu şeridin besinleri arasında.'),
    Cut('evolved',23500,'meal',83199,0,'Deniz çayırında',
        '78. nesilden bir şerit, deniz tabanının hemen üzerinde yüzüyor.',
        '83199 numara deniz çayırından 40,37 birim besin aldı.',
        radius=12,az=-.87,el=.8, middle='Bu derinlikte otlar yüzücünün yolunu kesmiyor.'),
    Cut('evolved',28335,'census',86798,0,'Darboğaz',
        'İlk nüfus zirvesinde 758 yüzücü vardı. Şimdi deniz seyrekleşti.',
        '47 canlı kaldı. Bu, ilk kol tükendikten sonraki en düşük sayı.',
        radius=16,az=1.9,el=.94, middle='Kameramız 103. nesilden 86798 numaralı şeridi izliyor.'),
    Cut('evolved',33004,'raid',89663,90673,'Yüzeye yakın',
        '89663 numaralı vatoz suyun sığ katmanında dolaşıyor.',
        'Vatoz 90673 numaralı yumurtadan 46,54 birim besin aldı.',
        radius=12,az=-.6,el=1.05, middle='Beyaz bir yumurta vatozun hemen önünde.'),
    Cut('evolved',38557,'hatch',94230,0,'Derindeki yavru',
        'Bu yumurtanın içinde 138. nesilden bir yavru var.',
        '94230 numaralı şerit yumurtadan çıktı. İlk enerji değeri 80.',
        16,34,10,.25,.81, middle='Kamera yüzeyden 11,5 birim aşağıda bekleyen yumurtaya dönüyor.'),
    Cut('evolved',43004,'ambush',97730,95835,'Avcıyken av olmak',
        'İki şeridin arasındayız. Turuncu olan 95835 numara.',
        'Üç adım sonra sıra ona geldi. 97730, az önce avlanan şeridi yakaladı.',
        radius=16,az=1.1,el=1.05,seconds=28,
        middle='43.001. adımda turuncu şerit, 97946 numaralı avı yakalıyor.'),
    Cut('evolved',49005,'pack',100436,101452,'İki biçim, tek av',
        'Turkuaz vatoz ve mor şerit suyun üst katmanlarında buluşuyor.',
        'Aynı avdan vatoz 28,52 birim, şerit 26,81 birim besin aldı.',
        radius=18.5,az=-.55,el=1.16,ally=101415,seconds=28,
        middle='Turuncu vatoz aralarında. İki avcı da ona yöneliyor.'),
    Cut('evolved',50000,'census',101888,0,'Açık deniz',
        '186. nesilden bir vatozla son adımları izliyoruz.',
        '82 canlı ve 2 yumurta kaldı. Bu deneyde türleşme doğrulanmadı.',
        58,0,15,1.86,.77,seconds=26, middle='Bu soy 187. nesle kadar ulaştı. Dört vücut biçimi de hâlâ burada.'),
]

def jpeg(picture):
    buffer = io.BytesIO()
    picture.save(buffer, format='JPEG', quality=97, subsampling=0)
    return 'data:image/jpeg;base64,'+base64.b64encode(buffer.getvalue()).decode()


def load_scene(i, chains, bases):
    cut = CUTS[i]
    key = cut.origin
    if key == 'parent':
        raw = parent_frames()
        with closing(readonly(source('Straits'))) as db:
            ends = [db.execute('SELECT * FROM steps WHERE t=?', (t,)).fetchone()
                    for t in (cut.lo,cut.hi)]
    else:
        rows = list(scan(chains[key],cut.lo,cut.hi))
        raw = [unpack(r) for r in rows]
        ends = [rows[0],rows[-1]]
    if [f['m']['t'] for f in raw] != list(range(cut.lo,cut.hi+1)):
        raise ValueError('Discontinuous shot')
    if key not in bases:
        bases[key] = background(chains.get(key,chains['evolved']),key,
                                heading=LABELS[key] if key=='parent' else None)
    maps = [jpeg(render_pose(bases[key],r,f)) for r,f in zip(ends,[raw[0],raw[-1]])]
    if cut.t==10958:
        assert [74494,74450,73471,10969,36] in raw[cut.before-5]['events']['eggs']
    if cut.t==43004:
        assert any(x[:3]==[95835,5,97946] for x in raw[cut.before-3]['events']['links'])
    scene = frame_shot(raw,LABELS[key],cut.t,cut.key,cut.actor,cut.partner,cut.title,
                       cut.lead,cut.result,cut.radius,cut.az,cut.el,cut.ally or None)
    return dict(scene,maps=maps,number=i+1,total=len(CUTS),middle=cut.middle,
                duration=cut.seconds,parent=key=='parent')


def template(chain):
    r = restore(chain[0][2],0)
    p, = r.w.pools
    data = dict(terrain=dict(bed=p.bed,atlas=p.atlas.public(r.w.cfg)),scenes=[])
    code = '\n'.join([three(),(ROOT/'shelf.js').read_text('utf8'),(ROOT/'scene.js').read_text('utf8')])
    page = (ROOT/'documentary.html').read_text('utf8').replace('/*LIB*/',code)
    page = page.replace('/*DATA*/null', json.dumps(data,separators=(',',':')))
    page = page.removesuffix('\n').removesuffix('</html>')
    file = WORK/'camera.html'
    file.write_text(page+'<script>\n'+(ROOT/'dive.js').read_text('utf8')+'\n</script></html>',encoding='utf8')
    return file.as_uri()+'?film=1'


def movie(selected,preview=False):
    from playwright.sync_api import sync_playwright
    WORK.mkdir(exist_ok=True,parents=True)
    bases = {}
    chains = {key:catalog(key) for key in ORIGIN}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11'])
        page = browser.new_page(viewport=dict(width=1920,height=1080))
        errors = []
        page.on('pageerror',lambda err:errors.append(str(err)))
        page.goto(template(chains['evolved']),timeout=90000)
        for i in selected:
            scene = load_scene(i,chains,bases)
            page.evaluate('prepareDive',scene)
            if preview:
                for j,u in enumerate([0,.087,.12,.28,.53,.59,.69,.85,.917,1]):
                    data = page.evaluate('shoot',u)
                    (WORK/f'preview{i:02}-{j}.jpg').write_bytes(base64.b64decode(data))
            else:
                length = scene['duration']*FPS
                dest = WORK/f'dive{i:02}.mp4'
                tmp = dest.with_suffix('.partial.mp4')
                proc = encoder(tmp,jpeg=True)
                try:
                    for j in range(length):
                        data = page.evaluate('shoot',j/(length-1))
                        proc.stdin.write(base64.b64decode(data))
                finally:
                    proc.stdin.close()
                    proc.wait()
                if proc.returncode or frames(tmp)!=length:
                    raise ValueError('Incomplete movie')
                tmp.replace(dest)
            if errors:
                raise RuntimeError(errors)
            print(i,scene['title'],flush=True)
        browser.close()


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--preview',action='store_true')
    parser.add_argument('indices',nargs='*',type=int)
    args = parser.parse_args()
    movie(args.indices or range(len(CUTS)),args.preview)
