"""Verify the offline comparison, its desktop link, and both group filters."""
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright, expect

from .journal import BASE
from .survey import labels,END
from .station import Station
from .desktop import serve


def check(path,full=True,continued=False):
    start,finish=(END,150000) if continued else (100000,END)
    def step(t):
        return f'{t:,}. adım'.replace(',','.')
    assert labels('split')[1:3]==['Tür A','Tür B']
    assert labels('diverged')[1:3]==['Ekotip A','Ekotip B']
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11'])
        p=b.new_page(viewport=dict(width=1440,height=960),offline=True)
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.goto(path.resolve().as_uri())
        expect(p.locator('#title')).to_have_text('Boğazlar Denizi')
        assert p.evaluate("arms.every(a=>a.series.every(s=>s.groups[0].pop===s.animals.length && s.groups[1].pop+s.groups[2].pop===s.animals.length && s.groups.slice(3).reduce((v,q)=>v+q.pop,0)===s.animals.length))")
        if full:
            assert p.evaluate('current().t')==finish
            if continued:
                expect(p.locator('#changes tr')).to_have_count(7)
                expect(p.locator('#tests')).to_contain_text('7.877 / 11.246')
                assert p.evaluate('arms.every(a=>a.series.length===477 && a.summary.episodes===0)')
                p.click('#form')
                p.click('#groups tr[data-group="6"] button')
                expect(p.locator('#compare')).to_contain_text('145')
                expect(p.locator('#compare')).to_contain_text('152')
                p.screenshot(path=BASE/'history/.work/paired-results.png',full_page=True)
                p.click('#eco')
            else:
                p.screenshot(path=BASE/'history/.work/straits-results.png',full_page=True)
        p.click('#groups tr[data-group="1"] button')
        assert p.inner_text('#detail').startswith(('Ekotip A','Tür A'))
        p.click('#iso')
        expect(p.locator('#trend')).to_have_text('Üreme yalıtımı')
        p.click('#control')
        expect(p.locator('#title')).to_have_text('Ufuk Denizi')
        p.click('#prev')
        p.click('#form')
        expect(p.locator('#groups tr')).to_have_count(5)
        p.click('#groups tr[data-group="4"] button')
        expect(p.locator('#detail')).to_contain_text('Vatoz')
        p.click('#labels')
        p.locator('#seek').press('Home')
        expect(p.locator('#step')).to_have_text(step(start))
        assert p.evaluate("current().groups.every(q=>q.born===0&&q.died===0&&q.hunts===0&&q.share===null)")
        p.click('#play')
        expect(p.locator('#step')).to_have_text(step(start+100))
        p.click('#play')
        p.set_viewport_size(dict(width=390,height=844))
        assert p.evaluate('document.body.scrollWidth<=innerWidth')
        p.click('#new')
        p.locator('#seek').press('End')
        if full:
            assert f'V-Straits-{start}-{finish}' in p.get_attribute('#history','href')
        if full and continued:
            with TemporaryDirectory() as tmp, serve(Station(Path(tmp))) as http:
                Thread(target=http.serve_forever,daemon=True).start()
                try:
                    p.context.set_offline(False)
                    p.goto('http://127.0.0.1:'+str(http.server_port)+'/')
                    with p.expect_popup() as other:
                        p.click('nav a[href="/Turler-150000.html"]')
                    expect(other.value.locator('#step')).to_have_text(step(finish))
                    other.value.click('#earlier')
                    expect(other.value.locator('#step')).to_have_text('102.400. adım')
                    other.value.close()
                finally:
                    http.shutdown()
        b.close()
        assert not errors,errors
    print('OK: populations, form and ecotype filters, time slider, map, mobile, comparison')


if __name__=='__main__':
    check(BASE/'raporlar/Turler.html')
    check(BASE/'raporlar/Turler-150000.html',continued=True)
