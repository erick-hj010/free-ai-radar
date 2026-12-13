import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import runpy
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch


PACKAGE = Path(__file__).resolve().parents[1]
SOURCE = PACKAGE
TODAY = '2026-12-13'
URL = 'https://example.invalid/api'


def entry(name='示例', **changes):
    return dict(dict(name=name, cat='API额度', quota='免费', card='none', url=URL,
                     verified='2026-12-10', status='alive'), **changes)


def data(*rows):
    return dict(updated=TODAY, entries=list(rows), count=len(rows))


def response(payload):
    return io.BytesIO(json.dumps(payload, ensure_ascii=False).encode())


def module(script):
    spec = importlib.util.spec_from_file_location(script.stem, script)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


class RadarCase(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, {'HOME': str(self.root),
                          'XDG_CACHE_HOME': str(self.root / 'cache')}, clear=True))
        self.http = self.enterContext(patch('urllib.request.urlopen', side_effect=AssertionError('offline')))
        for target in ('socket.getaddrinfo', 'socket.socket.connect', 'socket.socket.connect_ex'):
            guard = self.enterContext(patch(target, side_effect=AssertionError('offline')))
            self.addCleanup(guard.assert_not_called)
        self.enterContext(patch('time.strftime', side_effect=lambda fmt: TODAY if fmt == '%Y-%m-%d' else TODAY + ' 12:34'))
        self.scripts = self.root / 'scripts'
        shutil.copytree(SOURCE / 'scripts', self.scripts)
        self.query = module(self.scripts / 'query.py')
        self.links = module(self.scripts / 'check_links.py')
        self.render = module(self.scripts / 'render_readme.py')
        self.local = self.root / 'data/entries.json'
        self.local.parent.mkdir()
        self.readme = self.root / 'README.md'
        self.save(entry())

    def save(self, *rows):
        self.local.write_text(json.dumps(data(*rows)), encoding='utf-8')

    def capture(self, function, *args, **kwargs):
        self.out, self.err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(self.out), contextlib.redirect_stderr(self.err):
            return function(*args, **kwargs)

    def cli(self, *args, script='query.py'):
        path = str(self.scripts / script)
        with patch.object(sys, 'argv', [path, *args]), self.assertRaises(SystemExit) as exited:
            self.capture(runpy.run_path, path, run_name='__main__')
        return exited.exception.code

    def result(self, *args):
        self.assertEqual(self.cli('--offline', '--json', *args), 0)
        self.http.assert_not_called()
        result = json.loads(self.out.getvalue())
        self.assertEqual(result['count'], len(result['entries']))
        return result
