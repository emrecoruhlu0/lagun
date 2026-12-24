"""Dell'deki filmlerin aralık sunumu. SSH yerine yerel bir süreç kullanılır."""
import http.client
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest import mock

from . import desktop, remote_film
from .station import Station

NAME = 'Derine.mp4'
DATA = bytes(range(256))*4000
PRINT = 'import sys;d=bytes(range(256))*4000;sys.stdout.buffer.write(d[int(sys.argv[1]):][:int(sys.argv[2])])'


def fake(name, low, count, route):
    if route == 'broken':
        return [sys.executable, '-c', '']
    return [sys.executable, '-c', PRINT, str(low), str(count)]


class RemoteFilm(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        for patch in (mock.patch.object(desktop, 'BASE', Path(work.name)),
                      mock.patch.object(remote_film, 'BASE', Path(work.name)),
                      mock.patch.object(remote_film, 'catalog', lambda: {NAME: dict(bytes=len(DATA))}),
                      mock.patch.object(remote_film, 'command', fake),
                      mock.patch.object(remote_film, 'ROUTES', ['broken', 'working'])):
            patch.start()
            self.addCleanup(patch.stop)
        server = desktop.serve(Station(Path(work.name)))
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.port = server.server_port

    def get(self, name=NAME, **headers):
        client = http.client.HTTPConnection('127.0.0.1', self.port, timeout=20)
        self.addCleanup(client.close)
        client.request('GET', '/Filmler/'+name, headers=headers)
        reply = client.getresponse()
        return reply, reply.read()

    def test_ranges(self):
        size = len(DATA)
        for header, low, high in (('bytes=2-45', 2, 45), (f'bytes={size-9}-', size-9, size-1),
                                  ('bytes=-7', size-7, size-1), ('bytes=300000-900000', 300000, 900000)):
            reply, body = self.get(Range=header)
            self.assertEqual(reply.status, 206)
            self.assertEqual(reply.getheader('Content-Range'), f'bytes {low}-{high}/{size}')
            self.assertEqual(body, DATA[low:high+1])
        reply, body = self.get()
        self.assertEqual((reply.status, body), (200, DATA))
        self.assertEqual(self.get(Range=f'bytes={size}-')[0].status, 416)
        # Çalışan yol öne alınır.
        self.assertEqual(remote_film.ROUTES[0], 'working')

    def test_unreachable(self):
        with mock.patch.object(remote_film, 'ROUTES', ['broken']):
            self.assertEqual(self.get()[0].status, 502)

    def test_unknown_film(self):
        self.assertEqual(self.get('Bogazlar.mp4')[0].status, 404)

    def test_local_copy_first(self):
        folder = remote_film.BASE/'Filmler'
        folder.mkdir()
        (folder/NAME).write_bytes(b'yerel kopya')
        self.assertEqual(self.get()[1], b'yerel kopya')


if __name__ == '__main__':
    unittest.main()
