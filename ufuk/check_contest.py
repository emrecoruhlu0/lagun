"""Check the saved census, gene pools, capture ledger and offline report."""
import csv
import json
from playwright.sync_api import sync_playwright
from .journal import BASE
from .contest_report import END, START, MODES, FUTURES, MOBILE, CAP, comparisons


def verify(data,expected=FUTURES):
    assert tuple(data['futures'])==expected
    n=len(expected)*len(MODES)
    assert len(data['worlds'])==2
    for w in data['worlds']:
        assert len(w['arms'])==n and comparisons(w)==w['comparison']
        assert len({a['source'] for a in w['arms']})==1
        initial=w['arms'][0]['census'][0]
        guards=[]
        for a in w['arms']:
            c=a['census']
            assert len(c)==END-START+1 and c[0]==initial
            assert len(a['samples'])==21 and len(a['periods'])==3
            assert all(0<=r[0]+r[1]<=a['capacity'] and sum(r[3:7])==r[7]<=MOBILE for r in c)
            if a['mode']=='control':
                assert all(all(0<=x<=limit for x,limit in zip(r[3:7],CAP,strict=True)) for r in c)
            if a['mode']=='race':
                guards.append(a['samples'][0]['guard'])
                assert a['periods'][0]['defense']['bursts']>0
            p,left,right=a['periods']
            for key in ('episodes','exposure','smallAttempts','mainHits'):
                assert p[key]==left[key]+right[key]
            assert p['exposure']==sum(r[0] for r in c[:-1])
            assert p['kills']==[x+y for x,y in zip(left['kills'],right['kills'],strict=True)]
            assert p['episodes']==a['samples'][-1]['isolation']['episodes']-a['samples'][0]['isolation']['episodes']
            for j,r in enumerate(c[::100]):
                s=a['samples'][j]
                assert s['small']==r[3:7] and s['groups'][0]['pop']==r[0]
            for i,g in enumerate(p['mobile']):
                values=a['selection'][i]
                assert len(values)==(5 if a['mode']=='race' else 2) if g['end'] else not values
                last=a['ancestry'][-1]['groups'][i]
                for j,value in enumerate(values):
                    assert abs(value['end']-value['start']-value['between']-value['within'])<1e-12
                    target=[last['swim'],last['sense'],*((a['samples'][-1]['guard'] or [[]]*4)[i])][j]
                    assert abs(value['end']-target)<.00001
                assert c[0][3+i]+g['born']==g['lost']+g['eaten']+g['other']+c[-1][3+i]
                assert min(r[3+i] for r in c)==a['extrema'][3+i]['low']
                assert max(r[3+i] for r in c)==a['extrema'][3+i]['high']
                for v in a['ancestry']:
                    group=v['groups'][i]
                    assert sum(group['lines'].values())==sum(group['old'].values())==c[v['t']-START][3+i]
        assert len(guards)==len(expected) and all(g==guards[0] for g in guards)


def check(folder=BASE,expected=FUTURES):
    data=json.loads((folder/'history/av_savunma.json').read_text('utf8'))
    verify(data,expected)
    for f,n in [('av_savunma',1),('av_gruplari',6),('av_soylari',4)]:
        with (folder/'history'/(f+'.csv')).open(encoding='utf-8-sig',newline='') as file:
            header,*rows=csv.reader(file,delimiter=';')
            assert len(rows)==2*len(MODES)*len(expected)*3*n
            assert all(len(r)==len(header) for r in rows)
    with (folder/'history/av_secim.csv').open(encoding='utf-8-sig',newline='') as file:
        rows=list(csv.reader(file,delimiter=';'))
        assert len(rows)==1+sum(len(g) for w in data['worlds'] for a in w['arms'] for g in a['selection'])
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome')
        page=browser.new_page(viewport=dict(width=1440,height=1070))
        errors=[]
        page.on('pageerror',lambda exc:errors.append(str(exc)))
        page.goto((folder/'raporlar/Av-Savunma.html').as_uri())
        assert not errors,errors
        assert page.locator('#all tbody tr').count()==3*len(expected)
        page.screenshot(path=folder/'history/Av-Savunma.png')
        for i,world in enumerate(data['worlds']):
            page.click(('#straits','#reference')[i])
            assert page.locator('#packRows a').count()==sum(len(a['packs']) for a in world['arms'])
            for j,future in enumerate(expected):
                page.select_option('#stream',str(future))
                assert page.locator('#plot polyline').count()==3
                assert page.locator('#groupRows tbody tr').count()==18
                page.select_option('#metric','7')
                page.locator('#cursor').fill('1000')
                assert page.evaluate('arms.map(a=>a.census[1000][7])')==[
                    a['census'][1000][7] for a in world['arms'][3*j:3*j+3]]
                assert '161.000' in page.inner_text('#values')
                for k in range(4):
                    page.select_option('#kind',str(k))
                    assert page.locator('#traits tbody tr').count()==3
                for k in range(3):
                    page.select_option('#period',index=k)
                    assert page.locator('#hunts tbody tr').count()==3
        page.set_viewport_size(dict(width=390,height=844))
        page.evaluate('document.querySelectorAll("details").forEach(x=>x.open=true)')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not errors,errors
        browser.close()
    print('OK',len(expected)*6,'runs, step census, ancestry, windows, CSV, desktop & mobile')


if __name__=='__main__':
    check()
