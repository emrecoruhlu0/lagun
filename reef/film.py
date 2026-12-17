"""A narrated visual tour of actual samples for reference seed 122."""
from pathlib import Path
import subprocess
from playwright.sync_api import sync_playwright
from .playback import ROOT
from .trials import priority

FPS = 24
CSS = """
footer,.headBtns,.hint,#layers,.tabs,#criteria,.controls,.scrubline {display:none!important}
aside{padding-top:22px}
#family{gap:6px}
.player{min-height:130px;display:flex;flex-direction:column;justify-content:center;gap:6px;padding:16px 23px}
.player h2{font-size:25px;font-weight:600;letter-spacing:-.4px}
.player p{font-size:18px;color:#c0d7d6}
.player .eyebrow{color:#67e7d1;font-size:12px;letter-spacing:1.5px}
.support{font-size:15px}
.waters{margin:0}
#stats h2{font-size:25px}
"""


def main():
    priority()
    with sync_playwright() as pp:
        browser = pp.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width':1440,'height':900}, reduced_motion='reduce')
        page.goto((ROOT.parent/'Bogaz.html').as_uri())
        page.wait_for_load_state('networkidle')
        page.wait_for_selector('#loading',state='hidden')
        page.add_style_tag(content=CSS)
        page.evaluate("""()=>{
          stop()
          const info=document.createElement('div')
          info.innerHTML='<div id="ch" class="eyebrow"></div><h2 id="msg"></h2><p id="caption"></p>'
          document.querySelector('.player').appendChild(info)
          window.take=([t,chapter,title,msg,who,colors])=>{
            tab=who?'family':'stats'
            chosen=who||null
            mode=colors
            show('cold',layers[mode][1]);show('hot',layers[mode][2])
            show('ch',chapter); show('msg',title); show('caption',msg)
            seekIndex(previousOrEqual(sim.frames,t,'t'))
          }
        }""")
        movie = ROOT.parent/'Bogaz.mp4'
        cmd = ['ffmpeg','-hide_banner','-loglevel','error','-y','-f','image2pipe','-framerate',str(FPS),
               '-vcodec','mjpeg','-i','-','-c:v','libx264','-threads','3','-preset','fast','-crf','17',
               '-pix_fmt','yuv420p','-movflags','+faststart',str(movie)]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        total = 0
        def scene(label,title,msg,start,stop,step,hold=0,who=0,colors=0,still=None,repeat=1):
            nonlocal total
            for t in range(start, stop+1, step):
                page.evaluate('a=>window.take(a)',[t,label,title,msg,who,colors])
                data=page.screenshot(type='jpeg',quality=94)
                proc.stdin.write(data*repeat)
                total += repeat
            for _ in range(round(hold*FPS)):
                proc.stdin.write(data)
                total += 1
            if still:
                page.screenshot(path=ROOT.parent/(still+'.png'))
            print(label,stop,round(total/FPS,1),'s',flush=True)
        try:
            scene('01   /   BAŞLANGIÇ','İki koy, ortak bir genom',
                  'Her koyda 29 kurucu var. Çevrenin desteklediği özellik batıda 0,10, doğuda 0,90.',
                  0,216,2,.4)
            scene('02   /   EŞEYLİ ÜREME','İki ebeveyn, tek yumurta',
                  '#37 ve #46, yavruya 40’ar enerji aktardı. Yumurta 462. adımda oluştu.',
                  462,476,2,2.1,59,still='Bogaz-yumurta',repeat=3)
            scene('02   /   KALITIM','İlk yavru 16 adım sonra çıktı',
                  '#59 iki ebeveynden de özellik aldı. Kesik çizgiler iki ebeveyni gösteriyor.',
                  478,618,2,1,59)
            scene('03   /   AYRIŞMA','Koylar birbirinden uzaklaşıyor',
                  'Renk uyum değerini gösteriyor. Sağdaki grafikte iki grubun ortalama farkını izle.',
                  640,35360,240,0)
            scene('03   /   TEMAS ÖNCESİ','45. nesil, 193 canlı',
                  'Uyum farkı 0,67. Ayrı yaşamak tek başına üreme yalıtımını göstermiyor.',
                  35800,35998,2,.4)
            scene('04   /   ORTAK ÇEVRE','Koyları karıştırdık',
                  'Hedef iki koyda da 0,50 oldu. Her 180 adımda canlıları yeniden dağıtıyoruz.',
                  36000,36284,2,0)
            scene('05   /   EŞ SEÇİMİ','İki grup kendi içinde ürüyor',
                  'Tercih uyum değerine bağlı. Doğrulama için beş ölçütün birlikte sürmesi gerekiyor.',
                  38800,38998,2,0)
            scene('05   /   39.000. ADIM','Modelde türleşme eşiği aşıldı',
                  'Son 2.000 adımda gruplar arasında 257 karşılaşma gerçekleşti. Hiçbiri kabul edilmedi.',
                  39000,39118,2,1.7,still='Bogaz-turlesme')
            scene('06   /   DENGE DEĞİŞİYOR','Küçük grup üreme gücünü kaybetti',
                  '39.400. adımda alt grubun başarılı iç eşleşmeleri sekizden az. Doğrulama düştü.',
                  39400,39500,2,2.3)
            scene('07   /   SOY TAKİBİ','Batı kurucularının soyu tükendi',
                  'Bu kez renkler soy kökenini gösteriyor. Kalan canlıların hepsi doğu kökenli.',
                  47800,48000,2,.7,colors=1)
            page.evaluate("()=>armAt('random',47800)")
            scene('08   /   AYNI GEÇMİŞ, RASTGELE EŞLEŞME','Rastgele eşleşmede soylar karıştı',
                  'Aynı 35.999. adıma döndük ve eş tercihini kaldırdık. İki soy da yavrulara aktarıldı.',
                  47800,48000,2,1.0,colors=1)
        finally:
            proc.stdin.close()
            browser.close()
            assert proc.wait()==0
        print(movie.name, movie.stat().st_size, 'bytes')


if __name__=='__main__':
    main()
