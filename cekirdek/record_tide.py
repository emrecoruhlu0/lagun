"""A guided cut of the actual seed 87 recording, no simulated inputs."""
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pp:
    browser=pp.chromium.launch()
    page=browser.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
    page.goto((Path(__file__).resolve().parents[1]/'raporlar/Serbest.html').resolve().as_uri())
    page.wait_for_function("document.querySelector('#popCount').innerText==='29 canlı'")
    page.evaluate("""()=>{
        $('hint').hidden=true;
        $('speed').hidden=true;
        $('play').hidden=true;
        $('next').hidden=true;
        $('restart').hidden=true;
        window.stepFilm=([t,id,label,message])=>{
            idx=Math.floor(t);
            f=frames[idx];
            if(id&&selected!==id){
                select(id);follow=true;magnify(2);updateFollow();
            }else if(!id&&selected){
                $('general').click();magnify(1);
            }
            text('badge',label);
            clip=id?clips.find(c=>c.e[1]===id):null;
            refresh();draw(t-idx);
            if(message){
                $('clue').hidden=false;
                $('clue').innerHTML=message;
            }
        };
    }""")
    video=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate','20','-vcodec','mjpeg','-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(Path(__file__).resolve().parents[1]/'medya/Serbest.mp4')],stdin=subprocess.PIPE)
    def write(n):
        data=page.screenshot(type='jpeg',quality=92)
        for _ in range(n):video.stdin.write(data)
    try:
        def scene(start,stop,rate,actor=0,hint='',hold=0):
            for i in range(round((stop-start)*20/rate)):
                page.evaluate('args=>window.stepFilm(args)',[start+i*rate/20,actor,f'{rate} adım/sn',hint])
                write(1)
            if hold:write(hold)
        scene(0,60,20,0,'<b>29 kurucu</b><br>Aynı genom ve %30 et eğilimi')
        scene(60,1338,360,0,'<b>Hızlandırılmış kayıt</b><br>Avlanma eşiği %42')
        scene(1338,1377,12,53,'<b>1. kuşak · #53</b><br>Et eğilimi %49,2')
        scene(1377,1392,4,53,'',38)
        scene(1392,1450,20,0,'<b>İlk av</b><br>1.391. adımda #53, #22’yi yakaladı.')
        scene(1450,2532,280,0,'<b>Hızlandırılmış kayıt</b><br>Renkler son 200 adımdaki besini gösterir.')
        scene(2532,2540,4,82,'',25)
        scene(2540,3000,150,0,'<b>3.000 adıma doğru</b><br>4 farklı birey toplam 22 av yakaladı.')
        page.evaluate('window.stepFilm([3000,0,"Deney sonu",""])')
        page.click('#compare')
        write(82)
    finally:
        video.stdin.close()
        browser.close()
        assert video.wait()==0
