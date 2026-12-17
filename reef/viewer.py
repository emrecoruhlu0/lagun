"""Local browser only. python -m reef.viewer"""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import gzip
import json
import secrets
import threading
import webbrowser

from .playback import Session, page, REFERENCE, CHANNEL_REFERENCE
from .model import Experiment


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def local(self):
        return self.headers.get('Host') == f'127.0.0.1:{self.server.server_port}'

    def reply(self, data, kind='application/json', status=200):
        body = data.encode('utf8')
        compressed = len(body) > 4096 and 'gzip' in self.headers.get('Accept-Encoding', '')
        if compressed:
            body = gzip.compress(body, 2)
        self.send_response(status)
        self.send_header('Content-Type', kind+'; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'none'; script-src 'unsafe-inline'; "
                         "style-src 'unsafe-inline'; img-src data:; connect-src 'self'; frame-ancestors 'none'")
        if compressed:
            self.send_header('Content-Encoding', 'gzip')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self.local() or self.path != '/':
            self.send_error(404)
            return
        self.reply(page(self.server.token), 'text/html')

    def do_POST(self):
        if not self.local() or self.path != '/lab' or self.headers.get('X-Reef') != self.server.token:
            self.send_error(403)
            return
        try:
            size = int(self.headers['Content-Length'])
            if not 0 < size <= 262144:
                raise ValueError('Size')
            data = json.loads(self.rfile.read(size))
            with self.server.lock:
                result = self.server.session.command(data)
                out = json.dumps(result, allow_nan=False, separators=(',', ':'))
        except (ValueError, TypeError, KeyError, OSError, OverflowError, RecursionError):
            self.reply('{"error":true}', status=400)
            return
        self.reply(out)


def server_for(session):
    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    server.lock = threading.Lock()
    server.token = secrets.token_urlsafe(32)
    server.session = session
    return server


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--seed', type=int)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--channel', action='store_true')
    group.add_argument('--atlas', action='store_true')
    group.add_argument('--niches', action='store_true')
    parser.add_argument('--no-browser', action='store_true')
    args = parser.parse_args()
    cfg = Experiment(seed=args.seed) if args.seed is not None else None
    ref = CHANNEL_REFERENCE if args.channel else REFERENCE
    folder = None
    if args.atlas or args.niches:
        from .ocean import experiment
        cfg = experiment(seed=73 if args.seed is None else args.seed)
        folder = ref.parent / 'saves' / ('niches' if args.niches else 'atlas')
        if args.niches:
            from dataclasses import replace
            cfg = replace(cfg,niches=True)
    with server_for(Session(cfg, reference=ref, folder=folder)) as server:
        url = f'http://127.0.0.1:{server.server_port}/'
        print(url, '   Ctrl+C ile durdur', flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
