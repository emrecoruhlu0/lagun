"""Record the portable replay at a deterministic time scale, including one inspection."""
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser=p.chromium.launch()
    page=browser.new_page(viewport={'width':1400,'height':900},reduced_motion='reduce')
    page.goto((Path(__file__).resolve().parents[1]/'raporlar/Lagun.html').resolve().as_uri())
    page.wait_for_function("document.querySelector('#prey').innerText==='24'")
    page.evaluate("""() => {
        $('hint').hidden=true;
        $('speed').hidden=true;
        window.record = function(t,mode,label){
            if(mode !== window.lastMode){
                if(mode==='hunter'){
                    select(1); follow=true; magnify(2);updateFollow()
                }else{
                    $('general').click();magnify(1);
                }
                window.lastMode=mode;
            }
            text('badge',label);
            idx=Math.floor(t/2);
            refresh();draw(t/2-idx)
        };
    }""")
    video=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate','20','-vcodec','mjpeg','-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(Path(__file__).resolve().parents[1]/'medya/Lagun.mp4')],stdin=subprocess.PIPE)
    try:
        for start,end,jump,mode in [(0,100,1,'all'),(100,200,1,'hunter'),(200,3000,6,'all'),(3000,3001,1,'all')]:
            for t in range(start,end,jump):
                label=f'{jump*20} adım/sn' if t<3000 else 'Deney sonu'
                page.evaluate('([t,mode,label])=>window.record(t,mode,label)',[t,mode,label])
                data=page.screenshot(type='jpeg',quality=92)
                for _ in range(40 if t==3000 else 1):
                    video.stdin.write(data)
    finally:
        video.stdin.close()
        browser.close()
        assert video.wait()==0
