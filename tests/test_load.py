import io
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event
from unittest.mock import patch

from radar_case import RadarCase, data, entry, response


class Load(RadarCase):
    def setUp(self):
        super().setUp()
        self.cache = Path(self.query.cache_path())
        self.remote = data(entry('远程'))
        self.http.side_effect = None
        self.http.return_value = response(self.remote)

    def seed(self, age=0, text=None):
        self.cache.parent.mkdir(parents=True, exist_ok=True)
        self.cache.write_text(text if text is not None else json.dumps(data(entry('缓存'))))
        os.utime(self.cache, (100000 - age,) * 2)
        self.enterContext(patch('time.time', return_value=100000))

    def test_paths(self):
        self.assertEqual(Path(self.query.local_path()).resolve(), self.local)
        self.assertEqual(self.cache, self.root / 'cache/free-ai-radar/entries.json')

    def test_home_fallback(self):
        for value in ('', None):
            if value is None:
                del os.environ['XDG_CACHE_HOME']
            else:
                os.environ['XDG_CACHE_HOME'] = value
            self.assertEqual(Path(self.query.cache_path()), self.root / '.cache/free-ai-radar/entries.json')

    def test_offline_ignores_refresh_and_cache(self):
        with patch.object(self.query, 'cache_path') as cache_path:
            result, source = self.query.load(offline=True, refresh=True)
        self.assertEqual(result, data(entry()))
        self.assertIn('本地', source)
        cache_path.assert_not_called()
        self.http.assert_not_called()

    def test_download_and_reuse(self):
        raw = self.http.return_value.getvalue()
        self.assertEqual(self.query.load(), (self.remote, '远程最新数据（GitHub Raw）'))
        self.assertEqual(self.cache.read_bytes(), raw)
        self.assertTrue(self.http.return_value.closed)
        self.assertEqual(self.query.load(), (self.remote, '远程数据缓存（6 小时内）'))
        self.http.assert_called_once()
        request = self.http.call_args.args[0]
        self.assertEqual(request.full_url, 'https://raw.githubusercontent.com/erick-hj010/free-ai-radar/main/data/entries.json')
        self.assertEqual(request.header_items(), [('User-agent', 'free-ai-radar/0.3')])
        self.assertEqual(self.http.call_args.kwargs, {'timeout': 15})

    def test_last_second(self):
        self.seed(21599)
        self.assertEqual(self.query.load()[0], data(entry('缓存')))
        self.http.assert_not_called()

    def test_exact_ttl(self):
        self.seed(21600)
        self.assertEqual(self.query.load()[0], self.remote)
        self.http.assert_called_once()

    def test_refresh_overwrites_fresh(self):
        self.seed()
        self.assertEqual(self.query.load(refresh=True)[0], self.remote)
        self.assertEqual(json.loads(self.cache.read_bytes()), self.remote)

    def test_corrupt_cache_repaired(self):
        self.seed(text='{')
        self.assertEqual(self.query.load()[0], self.remote)
        self.assertEqual(json.loads(self.cache.read_bytes()), self.remote)

    def test_cache_disappears_before_stat(self):
        self.seed()
        with patch('os.path.getmtime', side_effect=FileNotFoundError):
            self.assertEqual(self.query.load()[0], self.remote)

    def test_directory_denied(self):
        with patch('os.makedirs', side_effect=PermissionError):
            self.assertEqual(self.query.load()[0], self.remote)
        self.assertFalse(self.cache.exists())

    def test_cache_is_directory(self):
        self.cache.mkdir(parents=True)
        self.assertEqual(self.query.load()[0], self.remote)
        self.assertTrue(self.cache.is_dir())

    def test_timeout_falls_back_without_replacing_stale(self):
        self.seed(21601)
        previous = self.cache.read_bytes()
        self.http.side_effect = TimeoutError('timeout')
        self.assertEqual(self.capture(self.query.load)[0], data(entry()))
        self.assertIn('timeout', self.err.getvalue())
        self.assertFalse(self.out.getvalue())
        self.assertEqual(previous, self.cache.read_bytes())

    def test_bad_remote_encoding_and_json(self):
        for raw in (b'\xff', b'{', b''):
            with self.subTest(raw=raw):
                self.http.return_value = io.BytesIO(raw)
                self.assertEqual(self.capture(self.query.load)[0], data(entry()))
                self.assertIn('回退本地', self.err.getvalue())
                self.assertFalse(self.cache.exists())

    def test_missing_local(self):
        self.local.unlink()
        with self.assertRaises(FileNotFoundError):
            self.query.load(offline=True)

    def test_invalid_local(self):
        self.local.write_text('not json')
        with self.assertRaises(json.JSONDecodeError):
            self.query.load(offline=True)

    def test_parallel_cache_readers(self):
        self.seed()
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(lambda index: self.query.load()[0], range(12)))
        self.assertEqual(results, [data(entry('缓存'))] * 12)
        self.http.assert_not_called()

    def test_remote_missing_entries_falls_back(self):
        self.http.return_value = response({})
        self.assertEqual(self.capture(self.query.load)[0], data(entry()))
        self.assertFalse(self.cache.exists())

    def test_remote_dirty_entries_fall_back_without_caching(self):
        dirty = [None, 'x', {'name': '缺字段'}, entry(card='bogus'),
                 entry(expires=20261231), entry(verified=None)]
        for row in dirty:
            with self.subTest(row=row):
                self.http.return_value = response(data(row))
                self.assertEqual(self.capture(self.query.load)[0], data(entry()))
                self.assertFalse(self.cache.exists())

    def test_remote_missing_updated_falls_back(self):
        payload = data(entry('远程'))
        del payload['updated']
        self.http.return_value = response(payload)
        self.assertEqual(self.capture(self.query.load)[0], data(entry()))
        self.assertFalse(self.cache.exists())

    def test_dirty_cache_is_not_trusted(self):
        self.seed(text=json.dumps(data({'name': '缺字段'})))
        self.assertEqual(self.query.load()[0], self.remote)

    def test_concurrent_refresh_publishes_whole_document(self):
        opened, release = Event(), Event()
        original = open

        def pause_after_open(path, mode='r', **kwargs):
            stream = original(path, mode, **kwargs)
            if Path(path) == self.cache and mode == 'wb' and not opened.is_set():
                opened.set()
                release.wait(5)
            return stream

        longer = data(entry('long' * 50))
        self.http.side_effect = [response(self.remote), response(longer)]
        with patch.object(self.query, 'open', pause_after_open, create=True), ThreadPoolExecutor(1) as pool:
            first = pool.submit(self.query.load, refresh=True)
            try:
                opened.wait(1)
                second = self.query.load(refresh=True)
            finally:
                release.set()
            self.assertEqual(first.result()[0], self.remote)
            self.assertEqual(second[0], longer)
        self.assertIn(json.loads(self.cache.read_bytes()), [self.remote, longer])
