"""Offline and local checks for the two Derine edits and embedded chapters."""
from pathlib import Path
import json
import subprocess
import tempfile
import time
import threading
import cv2
from playwright.sync_api import sync_playwright
from .desktop import serve
from .station import Station
from .montage import BASE, OUTPUT, WORK, FILMS, FPS, ORIGINAL, index, sequence


def verify_film(long):
    path = OUTPUT/FILMS[int(long)]
    chapters, count = index(long)
    info = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_chapters',
        '-show_streams','-of','json',str(path)]))
    video, = [s for s in info['streams'] if s['codec_type']=='video']
    assert not any(s['codec_type']=='audio' for s in info['streams'])
    assert video['avg_frame_rate']=='30/1' and int(video['nb_frames'])==count
    assert (video['width'],video['height'])==(1920,1080)
    for tag,cut in zip(info['chapters'],chapters,strict=True):
        assert tag['tags']['title'].endswith(cut['title'])
        assert abs(float(tag['start_time'])-cut['frame']/FPS)<.001
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','5',
                    '-i',str(path),'-map','0:v','-f','null','-'],check=True)
    print(path.name,count,'kare, 19 bölüm, tam çözümleme başarılı.',flush=True)


def check_boundaries():
    """Compare both edges of every resumed overhead segment to its source."""
    def read(cap, i):
        assert cap.set(cv2.CAP_PROP_POS_FRAMES,i)
        ok,pic = cap.read()
        assert ok
        return pic
    def video(name):
        return cv2.VideoCapture(str(OUTPUT/name),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,3])
    movie = video(FILMS[1])
    sources = {key:video(name) for key,name in ORIGINAL.items()}
    errors = []
    offset = 0
    try:
        for kind,key,first,n,_ in sequence():
            if kind=='map':
                for j in (0,n-1):
                    actual = read(movie,offset+j)
                    # Compression noise rises with the number of swimmers.
                    # Check step identity against both neighbours, and test
                    # for a systematic colour shift independently of detail.
                    t = first+j
                    source = sources[key]
                    distances = {}
                    for k in range(max(0,t-1),t+2):
                        if k==max(0,t-1):
                            pic = read(source,k)
                        else:
                            ok,pic = source.read()
                            assert ok
                        distances[k] = cv2.absdiff(pic,actual).mean()
                        if k==t:
                            errors.append(max(abs(a-b) for a,b in zip(cv2.mean(pic),cv2.mean(actual))))
                    assert all(distances[t]<d for k,d in distances.items() if k!=t),distances
            offset += n
    finally:
        movie.release()
        for cap in sources.values():
            cap.release()
    assert len(errors)==34 and max(errors)<1,errors
    print(f'34 harita sınırı, en yüksek ortalama kanal farkı {max(errors):.3f}/255.',flush=True)


def check_player():
    with tempfile.TemporaryDirectory() as work,serve(Station(Path(work))) as http,sync_playwright() as pw:
        thread=threading.Thread(target=http.serve_forever,daemon=True)
        thread.start()
        url=f'http://127.0.0.1:{http.server_port}/'
        browser=pw.chromium.launch(channel='chrome')
        errors=[]
        try:
            page=browser.new_page(viewport=dict(width=1440,height=850))
            page.on('pageerror',lambda e:errors.append(str(e)))
            def wait(expression):
                # Use the automation API directly so the page can keep its CSP.
                deadline=time.monotonic()+12
                while not page.evaluate(expression):
                    if time.monotonic()>deadline:
                        raise AssertionError((expression, page.evaluate(
                            '[v.error?.message, v.duration, v.currentTime, v.readyState, active]'), errors))
                    page.wait_for_timeout(70)
            page.goto(url)
            assert page.locator('a[href="/Derine.html"]').is_visible()
            WORK.mkdir(exist_ok=True,parents=True)
            # Diskten açılan sayfa yalnızca yerel filmleri oynatır, Lagün Dell'dekileri de.
            local=all((OUTPUT/name).is_file() for name in FILMS)
            for src in [(BASE/'raporlar/Derine.html').as_uri()]*local+[url+'Derine.html']:
                page.goto(src)
                wait('v.readyState>=1 && v.duration>2200')
                assert page.locator('nav button').count()==19
                page.screenshot(path=str(WORK/'player.png'))
                page.locator('nav button').nth(6).click()
                wait('!v.paused && !v.seeking && v.currentTime>276 && v.currentTime<282')
                page.evaluate('v.pause(); v.currentTime=290')
                wait('!v.seeking && v.readyState>=2')
                page.click('[data-mode="0"]')
                wait('v.readyState>=1 && v.duration===473 && !v.seeking')
                assert abs(page.evaluate('v.currentTime')-156.6)<.2
                assert page.inner_text('#scene')=='İlk ortak av'
                page.click('#next')
                wait('!v.paused && !v.seeking && active===7')
                page.click('[data-mode="1"]')
                wait('v.duration>2200 && !v.seeking && active===7 && !v.paused')
                page.evaluate('v.pause();v.currentTime=480')
                wait('!v.seeking && active<0')
                page.click('[data-mode="0"]')
                wait('v.duration===473 && !v.seeking && active===8')
                page.set_viewport_size(dict(width=390,height=844))
                assert page.evaluate('document.body.scrollWidth<=innerWidth')
                page.screenshot(path=str(WORK/'mobile.png'))
                page.locator('nav button').last.click()
                wait('!v.paused && !v.seeking && active===18')
                page.click('#next')
                wait('!v.seeking && active===0')
                assert page.locator('#error').is_hidden()
                assert page.evaluate('[...document.images].every(im=>im.naturalWidth>0)')
                page.set_viewport_size(dict(width=1440,height=850))
            assert not errors,errors
            print('Oynatma, sahne seçimi, iki kurgu arasında geçiş ve mobil görünüm doğrulandı.',flush=True)
        finally:
            browser.close()
            http.shutdown()
            thread.join(3)


if __name__=='__main__':
    check_player()
    check_boundaries()
    verify_film(False)
    verify_film(True)
