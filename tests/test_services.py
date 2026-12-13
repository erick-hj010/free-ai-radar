import io
import os

from radar_case import RadarCase, TODAY, URL, entry, response


class Live(RadarCase):
    def probe(self, *models, limit=0):
        self.http.side_effect = [response({'data': models})]
        self.assertEqual(self.capture(self.query.live_openrouter, limit), 0)
        return self.out.getvalue()

    def test_empty_request_contract(self):
        self.assertIn('共 0 个模型，其中免费 0 个', self.probe())
        request = self.http.call_args.args[0]
        self.assertEqual(request.full_url, 'https://openrouter.ai/api/v1/models')
        self.assertEqual(request.header_items(), [('User-agent', 'free-ai-radar/0.3')])
        self.assertEqual(self.http.call_args.kwargs, {'timeout': 20})

    def test_sort_and_context(self):
        output = self.probe({'id': 'z:free', 'context_length': 0},
                            {'id': 'a', 'pricing': {'prompt': '0.0', 'completion': '0'}, 'context_length': 128000})
        self.assertIn('免费 2 个', output)
        self.assertIn('  a  上下文 128,000\n  z:free\n', output)
        self.assertIn(TODAY + ' 12:34', output)

    def test_reject_partial_paid_and_malformed_prices(self):
        prices = [None, {}, {'prompt': '0'}, {'prompt': '0', 'completion': '1'},
                  {'prompt': 'bad'}, {'prompt': [1]}, {'prompt': '1', 'completion': '0'}]
        output = self.probe(*[{'id': 'paid', 'pricing': price} for price in prices])
        self.assertIn('共 7 个模型，其中免费 0 个', output)
        self.assertNotIn('paid', output)

    def test_live_cli_limit_and_precedence(self):
        self.local.unlink()
        self.http.side_effect = [response({'data': [{'id': 'z:free'}, {'id': 'a:free'}]})]
        self.assertEqual(self.cli('--live', '--limit', '1', '--env', 'unused'), 0)
        self.assertIn('免费 2 个', self.out.getvalue())
        self.assertIn('a:free', self.out.getvalue())
        self.assertNotIn('z:free', self.out.getvalue())

    def test_live_failure_exit(self):
        for failure in (TimeoutError('mock'), io.BytesIO(b'{'), response([])):
            self.http.side_effect = [failure]
            self.assertEqual(self.cli('--live'), 1)
            self.assertIn('活体探针失败', self.out.getvalue())

    def test_missing_data(self):
        self.http.side_effect = [response({})]
        self.assertEqual(self.capture(self.query.live_openrouter), 0)
        self.assertIn('共 0 个模型', self.out.getvalue())

    def test_numeric_zero_is_free(self):
        self.assertIn('免费 1 个', self.probe({'id': 'basic', 'pricing': {'prompt': 0, 'completion': 0}}))

    def test_null_model_list_controlled_error(self):
        self.http.side_effect = [response({'data': None})]
        self.assertEqual(self.cli('--live'), 1)


class Env(RadarCase):
    def template(self, *rows, keyword=''):
        self.assertEqual(self.capture(self.query.env_template, rows, keyword), 0)
        return self.out.getvalue()

    def test_no_hit_only_lists_candidates(self):
        rows = [entry('included', base_url=URL), entry('excluded')]
        self.assertEqual(self.capture(self.query.env_template, rows, 'other'), 1)
        self.assertIn('included', self.out.getvalue())
        self.assertNotIn('excluded', self.out.getvalue())
        self.assertNotIn('_API_KEY=', self.out.getvalue())

    def test_case_insensitive_multiple_hits(self):
        output = self.template(entry('abc-x', base_url=URL), entry('ABC.y（说明）', base_url=URL),
                               entry('other', base_url=URL), keyword='AbC')
        self.assertIn('ABC_X_MODEL=', output)
        self.assertIn('ABC_Y_BASE_URL=' + URL, output)
        self.assertEqual(output.count('_API_KEY='), 2)
        self.assertNotIn('other', output)

    def test_chinese_fallback(self):
        self.assertIn('API_API_KEY=', self.template(entry('中文 示例', base_url=URL)))

    def test_explicit_prefix_placeholder(self):
        os.environ['DEMO_API_KEY'] = 'SYNTHETIC_MARKER'
        output = self.template(entry('中文', env_prefix='DEMO', base_url=URL, card='unknown'))
        self.assertIn('DEMO_API_KEY=sk-在这里填你领到的key', output)
        self.assertIn('绑卡未核实', output)
        self.assertNotIn('SYNTHETIC_MARKER', output + self.err.getvalue())

    def test_proprietary(self):
        output = self.template(entry('TTS', api_style='proprietary', base_url=URL))
        self.assertNotIn('_MODEL=', output)
        self.assertIn('非 OpenAI 兼容', output)
        self.assertIn('TTS_BASE_URL=', output)

    def test_proprietary_line_count(self):
        output = self.template(entry('TTS', api_style='proprietary', base_url=URL))
        self.assertNotIn('上面三行', output)
