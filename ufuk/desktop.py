"""Launch a single local Lagün station, reused by the desktop shortcut."""
from contextlib import closing, nullcontext
import hashlib
import http.client
from http.server import ThreadingHTTPServer
import json
import logging
from pathlib import Path
import secrets
import socket
import threading
import time
import webbrowser

from . import remote_film
from .journal import BASE, ROOT
from .station import Station
from .viewer import Local, three

MOVIES=('/Filmler/Iki-yuz-bin-adim.mp4','/Filmler/Yeni-genler.mp4','/Filmler/Devralinan-soy.mp4','/Filmler/Bogazlar.mp4',
        '/Filmler/Derine.mp4','/Filmler/Derine-uzun.mp4')
SIGNATURE = 'Lagun-Web6-' + hashlib.sha256(str(BASE.resolve()).encode()).hexdigest()[:16]
REPORTS = ('Etkiler.html', 'Derine.html', 'Belgesel.html', 'Denge-200000.html', 'Av-Savunma.html', 'Siginaklar.html', 'Avcilik-155000.html', 'Turler-150000.html', 'Turler.html', 'Av-Anlari.html', 'Besin-Agi.html', 'Devre-80000.html', 'Atim-75500.html', 'Evrim-75000.html', 'Gecmis.html', 'Beyin-Deneyi.html')


def page(token):
    html = (ROOT/'station.html').read_text(encoding='utf8')
    replay = ('<a href="/Av-Anlari.html" target="_blank" rel="noopener">'
              '<svg><use href="#go"/></svg>3B av anları</a>')
    if (BASE/'raporlar/Belgesel.html').is_file():
        replay=('<a href="/Belgesel.html" target="_blank" rel="noopener">'
                '<svg><use href="#eye"/></svg>Belgesel · İki başlangıç</a>')+replay
    if (BASE/'raporlar/Derine.html').is_file() and all(remote_film.available(Path(path).name) for path in MOVIES[-2:]):
        replay=('<a href="/Derine.html" target="_blank" rel="noopener">'
                '<svg><use href="#eye"/></svg>Derine · Uzun çekim</a>')+replay
    experiment = ('<a href="/Avcilik-155000.html" target="_blank" rel="noopener">'
                  '<svg><use href="#plot"/></svg>Avcılık deneyi</a>')
    if (BASE/'raporlar/Siginaklar.html').is_file():
        experiment = ('<a href="/Siginaklar.html" target="_blank" rel="noopener">'
                      '<svg><use href="#plot"/></svg>Sığınaklar</a>') + experiment
    if (BASE/'raporlar/Av-Savunma.html').is_file():
        experiment = ('<a href="/Av-Savunma.html" target="_blank" rel="noopener">'
                      '<svg><use href="#plot"/></svg>Av ve savunma</a>') + experiment
    balance = ('<a href="/Denge-200000.html" target="_blank" rel="noopener">Denge · 200.000 ↗</a>'
               if (BASE/'raporlar/Denge-200000.html').is_file() else '')
    report = 'Turler-150000.html' if (BASE/'raporlar/Turler-150000.html').is_file() else 'Turler.html'
    survey = (f'<a href="/{report}" target="_blank" rel="noopener">'
              '<svg><use href="#eye"/></svg>Türler ve haritalar</a>')
    return (html.replace('/*TOKEN*/null', json.dumps(token))
            .replace('<!--SURVEY-->', survey if (BASE/'raporlar'/report).is_file() else '')
            .replace('<!--HUNTING-->', experiment if (BASE/'raporlar/Avcilik-155000.html').is_file() else '')
            .replace('<!--REPLAY-->', replay if (BASE/'raporlar/Av-Anlari.html').is_file() else '')
            .replace('/*STYLE*/', (ROOT/'station.css').read_text('utf8')+(ROOT/'scope.css').read_text('utf8'))
            .replace('<!--ART-->', (ROOT/'lagoon.svg').read_text('utf8'))
            .replace('<!--SCOPE-->', (ROOT/'scope.html').read_text('utf8'))
            .replace('<!--BALANCE-->', balance)
            .replace('/*APP*/', (ROOT/'station.js').read_text('utf8').replace('/*SCOPE*/',(ROOT/'scope.js').read_text('utf8'))))


ALIASES = dict(zip(('/circuit', '/pulse', '/evolution', '/study'),
                   ('Devre-80000.html', 'Atim-75500.html', 'Evrim-75000.html', 'Beyin-Deneyi.html')))


class StationHandler(Local):
    def send_header(self, keyword, value):
        if keyword == 'Content-Security-Policy':
            value = value.replace("script-src 'unsafe-inline'", "script-src 'self' 'unsafe-inline'")
            if self.path.split('?',1)[0]=='/Derine.html':
                value += "; media-src 'self'"
        super().send_header(keyword, value)

    def movie(self,path):
        # Explicit allowlist in do_GET. Stream only the requested range, from
        # this disk or, for the films kept there, from Dell.
        import re
        remote=None if path.is_file() else remote_film.catalog()[path.name]
        with nullcontext() if remote else path.open('rb') as data:
            length=remote['bytes'] if remote else data.seek(0,2)
            header=self.headers.get('Range')
            low,high=0,length-1
            if header:
                match=re.fullmatch(r'bytes=(\d*)-(\d*)',header)
                if not match or not any(match.groups()) or len(header)>64:
                    return self.send_error(416)
                a,b=match.groups()
                if a:
                    low=int(a)
                    if b:
                        high=min(int(b),high)
                else:
                    low=max(0,length-int(b))
                if low>high:
                    return self.send_error(416)
            if remote:
                opened=remote_film.start(path.name,low,high-low+1)
                if opened is None:
                    return self.send_error(502)
                proc,first=opened
            self.send_response(206 if header else 200)
            self.send_header('Content-Type','video/mp4')
            self.send_header('Accept-Ranges','bytes')
            self.send_header('Content-Length',str(high-low+1))
            if header:
                self.send_header('Content-Range',f'bytes {low}-{high}/{length}')
            try:
                self.end_headers()
                if not remote:
                    data.seek(low)
                while low<=high:
                    if remote:
                        block,first=first or proc.stdout.read1(remote_film.BLOCK),b''
                    else:
                        block=data.read(min(256*1024,high-low+1))
                    if not block:
                        self.close_connection=True
                        break
                    self.wfile.write(block)
                    low+=len(block)
                    # A long film keeps the station open while it plays.
                    self.server.session.last_visit=time.monotonic()
            except (ConnectionAbortedError,ConnectionResetError,BrokenPipeError):
                self.close_connection=True
            finally:
                if remote:
                    remote_film.stop(proc)

    def do_GET(self):
        if not self.local():
            self.send_error(403)
            return
        path = self.path.split('?', 1)[0]
        self.server.session.last_visit = time.monotonic()
        if path == '/identity':
            self.reply(SIGNATURE, 'text/plain')
        elif path == '/':
            self.reply(page(self.server.token), 'text/html')
        elif path == '/ocean.js':
            lib = '\n'.join([three(), (ROOT/'shelf.js').read_text('utf8'), (ROOT/'scene.js').read_text('utf8'),
                             (ROOT/'observer.js').read_text('utf8')])
            self.reply(lib, 'text/javascript')
        elif path in ('/history','/Gecmis.html'):
            from .timeline import page as timeline
            self.reply(timeline(self.server.token, self.server.session.folder, desktop=True), 'text/html')
        elif path in MOVIES and remote_film.available(Path(path).name):
            self.movie(BASE/path[1:])
        elif path[1:] in REPORTS or path in ALIASES:
            self.reply((BASE/'raporlar'/ALIASES.get(path, path[1:])).read_text(encoding='utf8'), 'text/html')
        elif path == '/favicon.ico':
            self.send_response(204)
            self.end_headers()
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path == '/lab':
            try:
                super().do_POST()
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                self.close_connection = True
        else:
            self.send_error(404)


class Loopback(ThreadingHTTPServer):
    allow_reuse_address = False

    def server_bind(self):
        if hasattr(socket, 'SO_EXCLUSIVEADDRUSE'):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def serve(station, port=0):
    http = Loopback(('127.0.0.1', port), StationHandler)
    http.session = station
    http.token = secrets.token_urlsafe(32)
    http.lock = threading.Lock()
    http.timeout = 2.
    return http


def locate(ports=range(49630, 49640)):
    # Older versions may temporarily occupy a lower port. Scan occupied ports
    # before the first free one is used, even when a lower port just reopened.
    available = None
    for port in ports:
        try:
            server = serve(Station(), port)
            if available is None:
                available = server
            else:
                server.server_close()
        except OSError:
            with closing(http.client.HTTPConnection('127.0.0.1', port, timeout=1.5)) as client:
                try:
                    client.request('GET','/identity')
                    response = client.getresponse()
                    if response.status == 200 and response.read(100).decode('ascii') == SIGNATURE:
                        if available:
                            available.server_close()
                        return None, port
                except (OSError, http.client.HTTPException, UnicodeError):
                    continue
    if available:
        return available, available.server_port
    raise OSError('Lagün için boş yerel bağlantı noktası bulunamadı.')


def launch():
    http, port = locate()
    url = f'http://127.0.0.1:{port}/'
    if http is None:
        webbrowser.open(url)
        return
    with http:
        station = http.session
        logging.info('Lagün %s', url)
        webbrowser.open(url)
        try:
            while True:
                http.handle_request()
                with station.lock:
                    idle = time.monotonic() - station.last_visit
                    state = station.status['state']
                    if idle > 600 and state == 'paused':
                        station.command(dict(op='stop', id=station.status['id']))
                    if idle > 180 and state in ('idle', 'done', 'extinct', 'error'):
                        return
        finally:
            if station.worker and station.worker.is_alive():
                station.command(dict(op='stop', id=station.status['id']))
                station.worker.join(60)


if __name__ == '__main__':
    import os
    folder = Path(os.environ.get('LOCALAPPDATA', ROOT / 'saves')) / 'Lagun'
    folder.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(filename=folder / 'desktop.log', encoding='utf-8', level=logging.INFO,
                        format='%(asctime)s %(levelname)s %(message)s')
    try:
        launch()
    except Exception:
        logging.exception('Startup failed')
        if os.name == 'nt':
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, 'Lagün açılamadı. Ayrıntılar '+str(folder/'desktop.log'), 'Lagün', 16)
        raise
