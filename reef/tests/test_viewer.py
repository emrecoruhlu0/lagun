from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
import json
import urllib.request
import urllib.error

from reef.model import Experiment
from reef.playback import Session, Run, frame
from reef.viewer import server_for


class ViewerTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)
        self.session = Session(Experiment(contact=100), self.path/'example.json.gz', self.path)

    def test_commands_and_delta(self):
        c = self.session.command
        x = c(dict(op='state'))
        self.assertEqual(len(x['meta']), 58)
        self.assertEqual(x['history'][0]['step'], 0)
        y = c(dict(op='advance', n=100, version=x['version'], serial=x['serial'], samples=1))
        self.assertTrue(y['delta'])
        self.assertEqual(len(y['history']), 1)
        self.assertEqual(y['history'][0]['step'], 100)
        self.assertEqual(len(y['meta']), y['serial']-58)
        self.assertFalse(c(dict(op='advance', n=1, version=-1, serial=3))['delta'])
        c(dict(op='save'))
        saved = c(dict(op='state'))['frames']
        c(dict(op='new', config={'founder_energy': 180., 'seed': 7}))
        self.assertEqual(self.session.run.w.animals[0].energy, 180)
        self.assertEqual(saved, c(dict(op='load'))['frames'])

    def test_fork_from_reference(self):
        r = self.session.run
        r.advance(99)
        self.session.reference.write_bytes(r.freeze())
        c = self.session.command
        for arm in ('linked', 'random', 'independent', 'gradient'):
            x = c(dict(op='fork', arm=arm))
            self.assertEqual(x['frames'][0]['t'], 99)
            self.assertEqual(x['frames'][0], frame(r.w))
            c(dict(op='advance', n=2))
            self.assertEqual(self.session.run.w.in_contact, True)
            self.assertEqual(self.session.run.w.cfg.common, arm!='gradient')

    def test_stop_exactly_at_requested_event(self):
        r = Run(Experiment(contact=45,seed=763,founder_energy=180.))
        self.assertEqual(r.advance(100,'contact'),'contact')
        self.assertEqual(r.w.step,45)
        self.assertEqual(r.advance(1000,'egg'),'egg')
        self.assertEqual(r.w.events[-1][0],r.w.step)
        laid = r.w.step
        self.assertEqual(r.advance(100,'generation'),'generation')
        self.assertLessEqual(r.w.step,laid+16)
        with self.assertRaises(ValueError):
            r.advance(1,'invalid')

    def test_invalid_requests(self):
        c = self.session.command
        for payload in (dict(op='new', config={'width':-1}), dict(op='advance', n=120),
                        dict(op='advance', n=True), dict(op='fork', arm='-'), dict(op='eval')):
            with self.assertRaises(ValueError):
                c(payload)
        self.assertEqual(self.session.run.w.step, 0)

    def test_local_header_and_token(self):
        with server_for(self.session) as srv:
            th = Thread(target=srv.serve_forever, daemon=True)
            th.start()
            try:
                url = f'http://127.0.0.1:{srv.server_port}/lab'
                for headers in ({}, {'X-Reef':srv.token,'Host':'invalid.local'}):
                    req = urllib.request.Request(url, b'{}', headers=headers)
                    with self.assertRaises(urllib.error.HTTPError) as exc:
                        urllib.request.urlopen(req, timeout=5)
                    self.assertEqual(exc.exception.code,403)
                req = urllib.request.Request(url, b'{"op":"state"}', headers={'X-Reef':srv.token})
                with urllib.request.urlopen(req,timeout=5) as resp:
                    self.assertEqual(json.load(resp)['serial'],58)
            finally:
                srv.shutdown()
                th.join()

