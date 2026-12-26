"""Check the offline event viewer and optionally record its four scenes."""
import argparse
import subprocess

from playwright.sync_api import expect, sync_playwright

from .journal import BASE
from reef.trials import priority


def record(page):
    folder=BASE/'history'/'.work'
    folder.mkdir(parents=True,exist_ok=True)
    output=folder/'Av-Anlari.mp4'
    with subprocess.Popen([
        'ffmpeg','-loglevel','error','-f','image2pipe','-framerate','20',
        '-vcodec','mjpeg','-i','pipe:0','-c:v','libx264','-threads','2',
        '-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',
        '-y',str(output)
    ],stdin=subprocess.PIPE) as encoder:
        for i in range(4):
            for ms in range(0,6600,50):
                page.evaluate('([i,t]) => window.film(i,t)',[i,ms])
                if i==0 and ms==4100:
                    page.screenshot(path=folder/'Ortak-av-77618.png')
                encoder.stdin.write(page.screenshot(type='jpeg',quality=93))
            print(f'{i+1}/4',flush=True)
    if encoder.returncode:
        raise RuntimeError('ffmpeg failed')
    print(output)


def check(film=False):
    priority()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11'])
        p=browser.new_page(viewport={'width':1280,'height':720},offline=True)
        errors=[]
        p.on('pageerror',lambda err:errors.append(str(err)))
        p.goto((BASE/'raporlar/Av-Anlari.html').as_uri())
        expect(p.locator('#problem')).to_be_empty()
        events=[('77.618',[14145,14316,14522]),('77.625',[14367,13986]),
                ('77.636',[14464,14325]),('77.654',[14353,14615])]
        for i,(step,ids) in enumerate(events):
            p.locator('#tabs button').nth(i).click()
            p.locator('#lock').click()
            expect(p.locator('#step')).to_have_text(step+'. adım')
            expect(p.locator('#stamp')).to_have_text('TEMAS')
            expect(p.locator('#info')).to_contain_text('enerji')
            tags=p.locator('.tag:visible')
            expect(tags).to_have_count(len(ids))
            for j,identity in enumerate(ids):
                expect(tags.nth(j)).to_contain_text('#'+str(identity))
            p.mouse.move(600,320)
            p.mouse.down()
            p.mouse.move(700,360,steps=3)
            p.mouse.up()
            p.locator('#reset').click()
            p.locator('#seek').press('End')
            expect(p.locator('#stamp')).to_have_text('SONUÇ')
            expect(tags).to_have_count(len(ids)-1)
            p.locator('#seek').press('Home')
            expect(p.locator('#stamp')).to_have_text('YAKLAŞMA')
        assert not errors,errors
        print('4 offline replays OK',flush=True)
        if film:
            record(p)
        browser.close()
        assert not errors,errors


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--film',action='store_true')
    check(parser.parse_args().film)
