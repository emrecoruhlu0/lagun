"""Exercise the read-only, opt-in 3D observer with real recorded coordinates."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import sync_playwright, expect
from .desktop import serve
from .journal import ARCHIVES, BASE, metadata, readonly
from .station import Station

def fixture(folder):
    with closing(readonly(ARCHIVES/'V-Web-77000-77600.sqlite')) as source:
        info=metadata(source)
        samples=source.execute('select * from steps order by t limit 6').fetchall()
        ddl=source.execute("select sql from sqlite_master where type='table'").fetchall()

    def create(name,first,parent=None):
        dest=folder/(name+'.sqlite')
        with closing(sqlite3.connect(dest)) as db:
            for sql, in ddl:
                db.execute(sql)
            values=dict(info,run=name,start=samples[first]['t'],parent=parent,status='open',source_sha='boundary')
            db.executemany('insert into meta values (?,?)',[(k,json.dumps(v)) for k,v in values.items()])
            db.commit()
        append(name,first)
        return dest

    def append(name,n):
        with closing(sqlite3.connect(folder/(name+'.sqlite'))) as db:
            db.execute('insert into steps values ('+','.join('?'*len(samples[n]))+')',tuple(samples[n]))
            db.commit()

    return create,append


def check():
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        folder=Path(tmp)
        create,append=fixture(folder)
        dest=create('segment-one',0)
        station=Station(folder)
        assert not station.sources()['other']
        append('segment-one',1)
        before=dest.read_bytes()
        assert station.sources()['other'][0]['step']==77001
        with serve(station) as http:
            Thread(target=http.serve_forever,daemon=True).start()
            b=pw.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11'])
            try:
                p=b.new_page(viewport={'width':1366,'height':768})
                errors,requests=[],[]
                p.on('pageerror',lambda e: errors.append(str(e)))
                p.on('console',lambda m:errors.append(m.text[:200]) if m.type=='error' else None)
                p.on('request',lambda r:requests.append(r.post_data_json['op'] if r.method=='POST' else r.url.rsplit('/',1)[1]))
                p.add_init_script("""window.contexts=0
                    const old=HTMLCanvasElement.prototype.getContext
                    HTMLCanvasElement.prototype.getContext=function(k,...args){
                      if(k.includes('webgl'))window.contexts++
                      return old.call(this,k,...args)
                    }""")
                p.goto('http://127.0.0.1:'+str(http.server_port)+'/')
                p.click('#join')
                p.wait_for_selector('#flat')
                assert p.is_hidden('#operate') and p.is_hidden('#food')
                assert p.evaluate('window.contexts')==0
                assert 'ocean.js' not in requests and 'terrain' not in requests
                p.click('#mode')
                p.wait_for_selector('#water')
                expect(p.locator('#watchStatus')).to_contain_text('3B')
                assert p.evaluate('window.contexts')>0
                assert requests.count('terrain')==1
                assert before==dest.read_bytes()
                p.screenshot(path=BASE/'history/.work/external.png')
                p.click('#track')
                expect(p.locator('#selected')).to_contain_text('Derinlik')
                append('segment-one',2)
                expect(p.locator('#step')).to_have_text('77.002')
                p.click('#all')
                p.click('#zoomIn')
                p.evaluate("window.gl=document.querySelector('#water').getContext('webgl2')")
                p.click('#mode')
                p.wait_for_selector('#flat')
                assert p.evaluate('window.gl.isContextLost()')
                assert p.is_hidden('#track')
                append('segment-one',3)
                expect(p.locator('#step')).to_have_text('77.003')
                assert requests.count('terrain')==1
                p.click('#mode')
                p.wait_for_selector('#water')
                assert requests.count('terrain')==2
                create('segment-two',3,'segment-one')
                with closing(sqlite3.connect(dest)) as db:
                    db.execute("insert into anchors values (77003,'boundary',null)")
                    db.execute("update meta set value=? where key='status'",(json.dumps('complete'),))
                    db.commit()
                append('segment-two',4)
                expect(p.locator('#step')).to_have_text('77.004',timeout=10000)
                assert p.is_visible('#water') and requests.count('terrain')==2
                assert not {'start','pause','play','speed','stop'}.intersection(requests)
                assert station.worker is None
                p.click('#homeLink')
                p.click('#join')
                p.wait_for_selector('#flat')
                assert requests.count('terrain')==2
                assert not errors,errors
                print('OK: 2D default, lazy WebGL, camera, release, read-only, rollover, return')
            finally:
                b.close()
                http.shutdown()


if __name__=='__main__':
    check()
