"""Check offline four-arm comparisons and Lagün's shortcut without using the live station."""
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright,expect

from .desktop import serve
from .journal import BASE
from .station import Station


def check(folder=BASE):
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome')
        p=b.new_page(viewport=dict(width=1400,height=945),offline=True)
        errors=[]
        p.on('pageerror',lambda exc:errors.append(str(exc)))
        p.goto((folder/'raporlar/Avcilik-155000.html').as_uri())
        expect(p.locator('#table0 tr')).to_have_count(11)
        expect(p.locator('#groups tr')).to_have_count(7)
        assert p.evaluate('data.length===4&&data.every(a=>a.samples[0].t===150000)')
        p.screenshot(path=BASE/'history/.work/hunting.png',full_page=True)
        if folder==BASE:
            assert p.evaluate('data.every(a=>a.periods.length===6 && a.samples.length===51)')
            height=p.locator('#chart0').bounding_box()
            p.screenshot(path=BASE/'history/Avcilik-155000.png',
                         clip=dict(x=0,y=0,width=1400,height=height['y']+height['height']+12))
        p.select_option('#period','1')
        expect(p.locator('#range0')).to_have_text('150.000 – 151.000')
        expect(p.locator('#outcome')).to_contain_text('0 → 77')
        p.click('button[data-sea="1"]')
        expect(p.locator('#focus')).to_contain_text('Ufuk')
        expect(p.locator('#layer tr')).to_have_count(4)
        expect(p.locator('#packs a')).to_have_count(1)
        assert 'Web2-Reference' in p.locator('#packs a').first.get_attribute('href')
        for key in ('small','diet','pop','hunts'):
            p.click(f'button[data-key="{key}"]')
            assert p.evaluate("document.getElementById('chart0').width>0")
        p.set_viewport_size(dict(width=390,height=844))
        assert p.evaluate('document.body.scrollWidth<=innerWidth')
        p.select_option('#period','0')
        if folder==BASE:
            with TemporaryDirectory() as tmp,serve(Station(Path(tmp))) as http:
                Thread(target=http.serve_forever,daemon=True).start()
                try:
                    p.context.set_offline(False)
                    p.goto(f'http://127.0.0.1:{http.server_port}/')
                    with p.expect_popup() as popup:
                        p.click('nav a[href="/Avcilik-155000.html"]')
                    expect(popup.value.locator('#range0')).to_have_text('150.000 – 155.000')
                    popup.value.close()
                finally:
                    http.shutdown()
        b.close()
        assert not errors,errors
        print('Comparison, mobile layout, hunt links and charts passed')


if __name__=='__main__':
    check()
