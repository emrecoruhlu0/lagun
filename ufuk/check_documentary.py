"""Exercise the local cinema without joining a live simulation."""
from pathlib import Path
import tempfile
import threading
from playwright.sync_api import sync_playwright
from .desktop import serve
from .station import Station
from .overhead import OUTPUT
from .documentary import PAGE


def check():
    with tempfile.TemporaryDirectory() as work,serve(Station(Path(work))) as http,sync_playwright() as pw:
        thread=threading.Thread(target=http.serve_forever,daemon=True)
        thread.start()
        url=f'http://127.0.0.1:{http.server_port}/'
        browser=pw.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11'])
        errors=[]
        try:
            page=browser.new_page(viewport={'width':1440,'height':850})
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url)
            assert page.locator('a[href="/Belgesel.html"]').is_visible()
            for src in [PAGE.as_uri(),url+'Belgesel.html']:
                page.goto(src)
                page.click('#play')
                assert page.inner_text('#play')=='Oynat'
                for j in range(page.locator('#jump option').count()):
                    page.select_option('#jump',str(j))
                    page.evaluate('j=>{for(const u of [0,.3,.65,1])picture(j,u)}',j)
                    assert page.evaluate('currentShot')==j
                page.click('#forward')
                assert page.evaluate('currentShot')==0
                page.set_viewport_size(dict(width=390,height=844))
                assert page.evaluate('document.body.scrollWidth<=innerWidth')
                page.set_viewport_size(dict(width=1440,height=850))
            # Dell'deki filmlerin aralıklarını ufuk.test_remote_film sınar.
            for path in OUTPUT.glob('*.mp4'):
                resp=page.request.get(url+'Filmler/'+path.name,headers={'Range':'bytes=2-45'})
                with path.open('rb') as f:
                    assert resp.status==206 and resp.body()==f.read(46)[2:]
            assert not errors,errors
            print('Sahne geçişleri, çevrimdışı ve Lagün oynatma, mobil ve MP4 aralıkları doğrulandı.')
        finally:
            browser.close()
            http.shutdown()
            thread.join(3)


if __name__=='__main__':
    check()
