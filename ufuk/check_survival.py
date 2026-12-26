"""Check chart interaction, matched windows and group arithmetic offline."""
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright, expect

from .desktop import serve
from .journal import BASE
from .station import Station
from .survival import CAP, INITIAL, KINDS


def verify(data):
    for world in data['worlds']:
        for stage,arm in enumerate(world['arms']):
            main=arm['periods'][0]
            if stage==4:
                maps=arm['descent']['maps']
                assert len(maps)==1+(main['hi']-main['lo'])//1000
                for i,s in enumerate(maps):
                    sample=arm['samples'][10*i]
                    assert s['t']==sample['t']
                    for k,g in enumerate(s['groups']):
                        assert len(g['points'])==sample['small'][k]
                        roots={v[3] for v in g['points']}
                        assert len(roots)==g['founders']
                        if i:
                            assert roots<={v[3] for v in maps[i-1]['groups'][k]['points']}
                        assert sum(v[2] for v in g['points'])==sample['hidden'][k]
            assert stage==arm['stage']
            assert arm['samples'][0]['small']==list(INITIAL)
            assert len({(p['lo'],p['hi']) for p in arm['periods']})==len(arm['periods'])
            short=[p for p in arm['periods'] if p['hi']-p['lo']==1000]
            assert len(short)*1000==main['hi']-main['lo']
            assert sum(p['exposure'] for p in short)==main['exposure']
            assert sum(p['fullSteps'] for p in short)==main['fullSteps']
            assert len(arm['packs'])==main['kills'][2]
            m=arm['smallFamily']
            if main['hi']==data['match']:
                assert all(m[k]==v for k,v in arm['smallMatched'].items())
            assert m['participants']+m['repeat']<=main['groups'][0]['small']
            assert 0<=m['majorityRepeat']<=m['majority']<=m['completed']<=m['participants']
            for p in arm['periods']:
                assert sum(g['eaten'] for g in p['mobile'])==p['groups'][0]['small']<=p['smallAttempts']
                assert sum(p['kills'])==p['groups'][0]['hunts']
                for i,g in enumerate(p['mobile']):
                    assert g['start']+g['born']==g['end']+g['eaten']+g['other']+g['lost']
                    assert 0<=g['low']<=g['mean']<=g['high']<=CAP[i]
                    assert 0<=g['capSteps']<=p['hi']-p['lo']
                    if stage:
                        assert g['lost']==g['starved']+g['age']
            for i,k in enumerate(KINDS):
                g=main['mobile'][i]
                assert (k in arm['extinction'])==(not g['end'])
                for name in ('eaten','other','lost','born','capSteps'):
                    assert sum(p['mobile'][i][name] for p in short)==g[name]


def check(folder=BASE):
    work=BASE/'history/.work'
    work.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome')
        p=b.new_page(viewport=dict(width=1400,height=960),offline=True)
        p.set_default_timeout(60000)
        errors=[]
        p.on('pageerror',lambda exc:errors.append(str(exc)))
        p.goto((folder/'raporlar/Siginaklar.html').resolve().as_uri())
        verify(p.evaluate('data'))
        expect(p.locator('#charts svg')).to_have_count(2)
        expect(p.locator('#sea0 tbody tr')).to_have_count(5)
        expect(p.locator('#groups tbody tr')).to_have_count(7)
        expect(p.locator('#sea1 tbody tr').first).to_contain_text('Önceki ağ')
        p.screenshot(path=work/'shelter-full.png',full_page=True)
        box=p.locator('#overview').bounding_box()
        p.screenshot(path=folder/'history/Siginaklar.png',
                     clip=dict(x=0,y=0,width=1400,height=box['y']+box['height']+22))
        p.locator('#mapPanel').screenshot(path=folder/'history/Soylar.png')
        expect(p.locator('#maps canvas')).to_have_count(2)
        p.select_option('#layer','cover')
        p.select_option('#mapTime','0')
        for j in (0,2,3,1):
            p.locator('#kinds button').nth(j).click()
            expect(p.locator('#genes tbody tr').first).to_contain_text(str(INITIAL[j])+' / '+str(INITIAL[j]))
        p.select_option('#layer','depth')
        for j in (1,2,3,0):
            p.locator('#modes button').nth(j).click()
            assert p.locator('#charts svg path').count()>=4
        p.locator('#step').fill('151000')
        expect(p.locator('#stamp')).to_have_text('151.000')
        expect(p.locator('.big').first).to_have_text('620')
        expect(p.locator('.big').last).to_have_text('664')
        if p.locator('#period option').count()>1:
            p.select_option('#period','1')
        expect(p.locator('#hunt tbody tr')).to_have_count(2)
        p.locator('#seas button').last.click()
        expect(p.locator('#which')).to_contain_text('Ufuk')
        expect(p.locator('#loss tbody tr')).to_have_count(4)
        if p.is_visible('#extent'):
            p.select_option('#extent',index=1)
            expect(p.locator('#hunt tbody tr')).to_have_count(1)
            assert p.evaluate("document.querySelector('#step').valueAsNumber===data.end")
        for w in (390,760,1024):
            p.set_viewport_size(dict(width=w,height=844))
            assert p.evaluate('document.body.scrollWidth<=innerWidth')
        if folder==BASE:
            with TemporaryDirectory() as tmp,serve(Station(Path(tmp))) as http:
                Thread(target=http.serve_forever,daemon=True).start()
                try:
                    p.context.set_offline(False)
                    p.goto(f'http://127.0.0.1:{http.server_port}/')
                    for w in (390,860,1130,1366):
                        p.set_viewport_size(dict(width=w,height=844))
                        assert p.evaluate('document.body.scrollWidth<=innerWidth')
                    with p.expect_popup() as popup:
                        p.click('nav a[href="/Siginaklar.html"]')
                    expect(popup.value.locator('#charts svg')).to_have_count(2)
                    popup.value.close()
                finally:
                    http.shutdown()
        b.close()
        assert not errors,errors
        print('Verified mobile ledger, stage comparisons, charts, windows and layout')


if __name__=='__main__':
    import sys
    check(Path(sys.argv[1]) if len(sys.argv)>1 else BASE)
