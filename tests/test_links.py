import io
import json
from unittest.mock import patch, call
from urllib.error import HTTPError, URLError

from radar_case import RadarCase, URL, entry


def status(code):
    stream = io.BytesIO()
    stream.status = code
    return stream


def error(code):
    return HTTPError(URL, code, 'mock', {}, None)


class Check(RadarCase):
    def test_head_success(self):
        stream = status(204)
        self.http.side_effect = [stream]
        self.assertEqual(self.links.check(URL), (204, None))
        self.http.assert_called_once()
        self.assertTrue(stream.closed)
        self.assertEqual(self.http.call_args.args[0].get_method(), 'HEAD')

    def test_http_fallback_and_request_contract(self):
        self.http.side_effect = [error(404), status(200)]
        self.assertEqual(self.links.check(URL), (200, None))
        self.assertEqual(len(self.http.call_args_list), 2)
        for attempt, method in zip(self.http.call_args_list, ['HEAD', 'GET']):
            request = attempt.args[0]
            self.assertEqual(request.get_method(), method)
            self.assertEqual(request.full_url, URL)
            self.assertEqual(request.header_items(), [('User-agent', 'Mozilla/5.0 (compatible; free-ai-radar-linkcheck/0.2)')])
            self.assertEqual(attempt.kwargs, {'timeout': 20})

    def test_timeout_retry(self):
        self.http.side_effect = [TimeoutError(), status(301)]
        self.assertEqual(self.links.check(URL), (301, None))

    def test_get_error_wins(self):
        self.http.side_effect = [error(403), error(410)]
        self.assertEqual(self.links.check(URL), (410, None))
        self.assertEqual(self.http.call_count, 2)

    def test_connection_errors(self):
        self.http.side_effect = [URLError('first'), TimeoutError('last')]
        self.assertEqual(self.links.check(URL), (None, 'last'))

    def test_invalid_url(self):
        code, reason = self.links.check('')
        self.assertIsNone(code)
        self.assertTrue(reason)
        self.http.assert_not_called()

    def test_empty(self):
        self.save()
        self.assertEqual(self.cli(script='check_links.py'), 0)
        self.assertEqual(json.loads(self.out.getvalue()), {'ok': 0, 'soft': [], 'bad': []})
        self.http.assert_not_called()

    def test_soft_only_cli(self):
        codes = [401, 403, 405, 429]
        self.save(*(entry(str(code)) for code in codes))
        self.http.side_effect = [error(code) for code in codes for attempt in range(2)]
        self.assertEqual(self.cli(script='check_links.py'), 0)
        self.assertEqual(json.loads(self.out.getvalue()), dict(ok=0, bad=[], soft=[
            dict(name=str(code), url=URL, code=code) for code in codes]))

    def test_mixed_cli(self):
        self.save(entry('跳过', status='dead'), entry('边缘', edge=True), entry('反爬'),
                  entry('失效'), entry('超时'))
        self.http.side_effect = [status(200), error(403), error(429), error(405), error(404),
                                 TimeoutError(), TimeoutError('slow')]
        self.assertEqual(self.cli(script='check_links.py'), 2)
        self.assertEqual(json.loads(self.out.getvalue()), dict(ok=1,
            soft=[dict(name='反爬', url=URL, code=429)],
            bad=[dict(name='失效', url=URL, code=404, error=None),
                 dict(name='超时', url=URL, code=None, error='slow')]))
        self.assertIn('超时', self.out.getvalue())
        self.assertFalse(self.err.getvalue())

    def test_classification_boundaries(self):
        codes = [199, 200, 399, 400, 402, 410, 500, 503, 599]
        self.save(*(entry(str(code), url=f'{URL}/{code}') for code in codes))
        with patch.object(self.links, 'check', side_effect=[(code, None) for code in codes]) as check:
            self.assertEqual(self.capture(self.links.main), 2)
            self.assertEqual(check.call_args_list, [call(f'{URL}/{code}') for code in codes])
        result = json.loads(self.out.getvalue())
        self.assertEqual(result['ok'], 3)
        self.assertEqual([item['code'] for item in result['bad']], codes[3:])

    def test_status_only_filter(self):
        self.save(entry('expired', expires='2000-01-01'), entry('paused', status='paused'))
        self.http.side_effect = [status(200)]
        self.assertEqual(self.capture(self.links.main), 0)
        self.http.assert_called_once()
        self.assertEqual(json.loads(self.out.getvalue())['ok'], 1)

    def test_malformed_file(self):
        self.local.write_text('[')
        with self.assertRaises(json.JSONDecodeError):
            self.links.main()
        self.http.assert_not_called()
