import json
from unittest.mock import patch

from radar_case import RadarCase, TODAY, URL, entry


class QueryCLI(RadarCase):
    def setUp(self):
        super().setUp()
        self.save(entry('old', expires='2026-12-12'), entry('today', expires=TODAY),
                  entry('dead', status='dead'), entry('edge', edge=True),
                  entry('card', card='card'), entry('unknown', card='unknown'),
                  entry('paid', card='paid'), entry('cloud', cat='云服务', expires='2026-12-14'))

    def names(self, *args):
        return [row['name'] for row in self.result(*args)['entries']]

    def test_default_expiry_and_metadata(self):
        result = self.result()
        self.assertEqual(result['updated'], TODAY)
        self.assertIn('本地', result['source'])
        self.assertEqual([row['name'] for row in result['entries']], ['today', 'cloud'])
        self.assertEqual(self.err.getvalue(), '')

    def test_no_card(self):
        self.assertEqual(self.names('--no-card'), ['today', 'cloud'])

    def test_edge(self):
        self.assertEqual(self.names('--edge'), ['today', 'edge', 'cloud'])

    def test_include_card_order(self):
        self.assertEqual(self.names('--include-card'), ['today', 'cloud', 'unknown', 'card', 'paid'])

    def test_no_card_conflicts_with_card_flags(self):
        for args in (('--no-card', '--include-card'), ('--no-card', '--card')):
            self.assertEqual(self.cli('--offline', *args), 2)
            self.assertIn('--no-card', self.err.getvalue())

    def test_card_priority(self):
        self.assertEqual(self.names('--card', '--include-card'), ['unknown', 'card'])

    def test_all_keeps_isolation(self):
        self.assertEqual(self.names('--all'), ['old', 'today', 'dead', 'edge', 'cloud'])

    def test_all_categories(self):
        self.assertEqual(self.names('--all', '--include-card', '--cat', '云服务'), ['cloud'])

    def test_empty_category_warning(self):
        self.assertEqual(self.names('--cat', '云'), [])
        self.assertIn('0 条', self.err.getvalue())
        self.assertIn('--edge', self.err.getvalue())

    def test_edge_no_warning(self):
        self.assertEqual(self.names('--cat', 'missing', '--edge'), [])
        self.assertFalse(self.err.getvalue())

    def test_category_ties_and_unknown(self):
        self.save(entry('other', cat='其他'), entry('older'), entry('new', verified=TODAY),
                  entry('tie'), entry('compute', cat='算力'))
        self.assertEqual(self.names('--sort', 'card'), ['new', 'older', 'tie', 'compute', 'other'])

    def test_date_crosses_groups(self):
        self.save(entry('older'), entry('latest', verified=TODAY, cat='域名', card='card'))
        self.assertEqual(self.names('--sort', 'date', '--include-card'), ['latest', 'older'])

    def test_empty_dataset(self):
        self.save()
        self.assertEqual(self.names(), [])

    def test_text_fields(self):
        self.save(entry(note='须实名', risk='小心', expires=TODAY, base_url=URL))
        self.assertEqual(self.cli('--offline'), 0)
        for phrase in ('命中 1 条', '默认只显示免绑卡', '[免绑卡][API额度] 示例', '额度：免费',
                       '入口：' + URL, '核实：2026-12-10', '状态：alive', '截止：' + TODAY,
                       'API 地址：' + URL, '风控：小心', '注意：须实名'):
            self.assertIn(phrase, self.out.getvalue())

    def test_card_text_no_default_notice(self):
        self.assertEqual(self.cli('--offline', '--card'), 0)
        self.assertIn('[绑卡未核实]', self.out.getvalue())
        self.assertNotIn('默认只显示', self.out.getvalue())

    def test_json_unicode_and_special_characters(self):
        self.save(entry('中文|"\n行'))
        self.assertEqual(self.names(), ['中文|"\n行'])
        self.assertIn('中文', self.out.getvalue())

    def test_help(self):
        self.assertEqual(self.cli('--help'), 0)
        self.assertIn('--refresh', self.out.getvalue())
        self.http.assert_not_called()

    def test_argument_errors_before_io(self):
        self.local.unlink()
        for args in [('--sort', 'bad'), ('--limit', '1.5'), ('--env',), ('--cat',), ('--bogus',)]:
            with self.subTest(args=args):
                self.assertEqual(self.cli(*args), 2)
                self.assertIn('usage:', self.err.getvalue())
                self.assertFalse(self.out.getvalue())
        self.http.assert_not_called()

    def test_load_flags(self):
        with patch.object(self.query, 'load', return_value=({'updated': TODAY, 'entries': []}, 'fake')) as load:
            with patch('sys.argv', ['query', '--refresh', '--json']):
                self.assertEqual(self.capture(self.query.main), 0)
            load.assert_called_once_with(offline=False, refresh=True)
            self.assertEqual(json.loads(self.out.getvalue())['source'], 'fake')

    def test_env_cli(self):
        self.save(entry('Example', base_url=URL))
        self.assertEqual(self.cli('--offline', '--env', 'example'), 0)
        self.assertIn('EXAMPLE_BASE_URL=' + URL, self.out.getvalue())
        self.assertEqual(self.cli('--offline', '--env', 'missing'), 1)

    def test_missing_local_field(self):
        self.save({'name': 'incomplete'})
        with self.assertRaisesRegex(KeyError, 'status'):
            self.cli('--offline')

    def test_offline_blocks_live(self):
        self.cli('--offline', '--live')
        self.http.assert_not_called()
