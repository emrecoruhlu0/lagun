"""One self-contained replay or a token-protected local laboratory."""
import argparse
import base64
from http.server import ThreadingHTTPServer
import secrets
import threading
import webbrowser
from datetime import datetime
from reef.viewer import Handler
from reef.long_sea import store
from .branch import OUT, ROOT, ARMS, MAPS, freeze, resume, lift
from .experiment import archive, views, snapshot, movie

BASE = ROOT.parent
SAVES = ROOT/'saves'


def three():
    # Expose local ES module exports in a private scope without network fetches.
    library = (ROOT/'vendor/three.js').read_text(encoding='utf8')
    code,names = library.rsplit('export{',1)
    exports = []
    for name in names.split('}')[0].split(','):
        parts = name.strip().split(' as ')
        exports.append(parts[-1]+':'+parts[0])
    license = (ROOT/'vendor/THREE-LICENSE.txt').read_text(encoding='utf8')
    return ('/*'+license+'*/\nconst THREE=(()=>{'+code+'\nreturn {'+','.join(exports)+'}})()')


def page(token=None):
    html = (ROOT/'index.html').read_text(encoding='utf8')
    shelf = (BASE/'reef/static/shelf.js').read_text(encoding='utf8')
    lib = three()+'\n'+shelf+'\n'+(ROOT/'scene.js').read_text(encoding='utf8')
    js = (ROOT/'app.js').read_text(encoding='utf8')
    data = '{}' if token else '{'+','.join('"'+key+'-'+arm+'":"'+
        base64.b64encode(views(key+'-'+arm).read_bytes()).decode()+'"'
        for key in MAPS for arm in ARMS)+'}'
    return (html.replace('/*CSS*/',(ROOT/'app.css').read_text(encoding='utf8'))
                .replace('/*LIB*/',lib).replace('/*APP*/',js)
                .replace('/*TOKEN*/null',repr(token) if token else 'null')
                .replace('/*DATA*/{}',data))


def build():
    (BASE/'raporlar/Okyanus-3D.html').write_text(page(),encoding='utf8')


class Lab:
    def __init__(self,folder=SAVES):
        self.folder = folder
        self.r = None
        self.revision = None

    def saves(self):
        return sorted([p.name for p in self.folder.glob('*.ocean.gz') if p.is_file()
                       and not p.is_symlink()],reverse=True)

    @staticmethod
    def points(name):
        suffix = '.ocean.gz'
        return sorted(int(p.name[len(name)+1:-len(suffix)]) for p in
                      OUT.glob(name+'-*'+suffix)
                      if p.name[len(name)+1:-len(suffix)].isdigit())

    def command(self,req):
        if not isinstance(req,dict):
            raise ValueError()
        action = req.get('action')
        if action=='list':
            return dict(saves=self.saves())
        if action=='load':
            key,arm = req['key'],req['arm']
            if key not in MAPS or arm not in ARMS:
                raise ValueError()
            name = key+'-'+arm
            point = req['point']
            if point=='start':
                r = lift(key,arm)
            elif point=='end':
                end = self.points(name)[-1]
                r = resume(archive(name,end).read_bytes())
            elif isinstance(point,str) and point.isdecimal() and int(point) in self.points(name):
                r = resume(archive(name,int(point)).read_bytes())
            elif (name=='delta-niche' and point in ('repeat1','repeat2')):
                more = name+'-'+point
                r = resume(archive(more,self.points(more)[-1]).read_bytes())
            elif point in self.saves():
                r = resume((self.folder/point).read_bytes())
            else:
                raise ValueError()
            self.r = r
            self.revision = secrets.token_hex(12)
            result = movie(r)
            result['saves'] = self.saves()
            o = result['origin']
            result['points'] = self.points(o['key']+'-'+o['arm'])
        else:
            if self.r is None or self.revision!=req.get('revision'):
                raise ValueError()
            r = self.r
            if action=='save':
                self.folder.mkdir(parents=True,exist_ok=True)
                o = r.w.pools[0].origin
                name = datetime.now().strftime('%Y%m%d-%H%M%S-%f')+f"-{o['key']}-{o['arm']}-{r.w.step}.ocean.gz"
                store(self.folder/name,freeze(r))
                return dict(saves=self.saves(),saved=name)
            if action!='advance' or type(req['count'])!=int or not 1<=req['count']<=200:
                raise ValueError()
            count = req['count']
            result = dict(frames=[],meta={})
            while count>0:
                stride = min(count,1 if req['count']<=10 else 25)
                ended = r.advance(stride)
                count -= stride
                if ended or not count:
                    break
                result['frames'].append(snapshot(r,result['meta']))
        result['revision'] = self.revision
        result['frames'].append(snapshot(r,result['meta']))
        durations = {h['step']:h['duration'] for h in r.history}
        for frame in result['frames']:
            m = frame['m']
            m['duration'] = durations[m['sample']]
        return result


class Local(Handler):
    def do_GET(self):
        if not self.local() or self.path!='/':
            self.send_error(404)
            return
        self.reply(page(self.server.token),'text/html')


def server_for(lab):
    server = ThreadingHTTPServer(('127.0.0.1',0),Local)
    server.lock = threading.Lock()
    server.token = secrets.token_urlsafe(32)
    server.session = lab
    return server


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--build',action='store_true')
    parser.add_argument('--no-browser',action='store_true')
    args = parser.parse_args()
    if args.build:
        build()
    else:
        with server_for(Lab()) as server:
            url = f'http://127.0.0.1:{server.server_port}/'
            print(url,'  Ctrl+C ile durdur',flush=True)
            if not args.no_browser:
                webbrowser.open(url)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
