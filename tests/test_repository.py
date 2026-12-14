from datetime import date
import json
import re
import textwrap
from unittest.mock import mock_open, patch
from urllib.parse import urlsplit

from radar_case import RadarCase, SOURCE, TODAY, URL


class Snapshot(RadarCase):
    def setUp(self):
        super().setUp()
        self.local.write_bytes((SOURCE / 'data/entries.json').read_bytes())
        self.dataset = json.loads(self.local.read_bytes())
        self.rows = self.dataset['entries']

    def test_count_and_unique_names(self):
        self.assertEqual(self.dataset['updated'], '2026-12-14')
        self.assertEqual(self.dataset['count'], len(self.rows))
        self.assertEqual(len({row['name'] for row in self.rows}), len(self.rows))

    def test_fields_and_dates(self):
        for row in self.rows:
            with self.subTest(name=row['name']):
                for field in ('name', 'cat', 'quota', 'card', 'url', 'verified', 'status'):
                    self.assertTrue(row[field].strip())
                self.assertIn(row['cat'], self.query.CAT_ORDER)
                self.assertIn(row['card'], self.query.CARD)
                self.assertIn(row['status'], ('alive', 'dead'))
                self.assertIsInstance(row.get('edge', False), bool)
                if row['card'] in ('unknown', 'card'):
                    self.assertTrue(row['risk'].strip())
                self.assertLessEqual(date.fromisoformat(row['verified']), date.fromisoformat(TODAY))
                if 'expires' in row:
                    self.assertEqual(date.fromisoformat(row['expires']).isoformat(), row['expires'])

    def test_public_url_shape(self):
        for row in self.rows:
            for field in ('url', 'base_url'):
                if field in row:
                    parsed = urlsplit(row[field])
                    self.assertEqual(parsed.scheme, 'https')
                    self.assertTrue(parsed.hostname)
                    self.assertIsNone(parsed.username)
                    self.assertIsNone(parsed.password)
                    self.assertNotRegex(row[field], r'\s')

    def test_env_assignments(self):
        prefixes = set()
        for row in self.rows:
            if 'base_url' not in row:
                continue
            prefix = row['env_prefix']
            self.assertRegex(prefix, r'^[A-Z_][A-Z0-9_]*$')
            self.assertNotIn(prefix, prefixes)
            prefixes.add(prefix)
            self.assertIn(row['api_style'], ['proprietary', 'openai-compatible'])
            self.assertEqual(self.capture(self.query.env_template, [row], row['name']), 0)
            assignments = [line for line in self.out.getvalue().splitlines() if line and not line.startswith('#')]
            expected = [prefix + '_API_KEY=sk-在这里填你领到的key', prefix + '_BASE_URL=' + row['base_url']]
            if row['api_style'] == 'openai-compatible':
                expected.append(prefix + '_MODEL=在这里填模型名')
            self.assertEqual(assignments, expected)
        self.assertEqual(len(prefixes), 10)

    def test_readme_snapshot(self):
        original = (SOURCE / 'README.md').read_bytes()
        self.readme.write_bytes(original)
        self.assertEqual(self.cli(script='render_readme.py'), 0)
        self.assertIn('无变化', self.out.getvalue())
        self.assertEqual(self.readme.read_bytes(), original)

    def test_filter_partition(self):
        default = self.result()['entries']
        cards = self.result('--card')['entries']
        full = self.result('--include-card', '--edge')['entries']
        edge = [row for row in full if row.get('edge')]
        self.assertEqual([len(group) for group in (default, cards, edge)], [21, 6, 3])
        self.assertCountEqual(full, default + cards + edge)
        self.assertCountEqual(self.result('--all', '--include-card')['entries'], self.rows)

    def test_after_expiration(self):
        with patch('time.strftime', return_value='2026-12-14'):
            self.assertEqual(self.result()['count'], 21)
            self.assertNotIn('SubQ', self.render.render(self.dataset))

    def test_documented_options(self):
        self.assertEqual(self.cli('--help'), 0)
        for doc in ('README.md', 'SKILL.md'):
            lines = (SOURCE / doc).read_text().splitlines()
            options = [flag for line in lines if line.startswith('python3 ') for flag in re.findall('--[a-z-]+', line)]
            self.assertTrue(options)
            for option in options:
                self.assertIn(option, self.out.getvalue())


class Workflow(RadarCase):
    def setUp(self):
        super().setUp()
        self.folder = SOURCE / '.github/workflows'
        self.link = (self.folder / 'link-check.yml').read_text()

    def test_issue_contract(self):
        template = (SOURCE / '.github/ISSUE_TEMPLATE/dead-entry.md').read_text()
        self.assertIn('labels: dead-entry', template)
        self.assertIn('不要贴你的 key 或支付信息', template)
        for fragment in ('contents: read', 'issues: write', 'cron: "17 2 * * *"',
                         'python3 scripts/check_links.py', "steps.check.outputs.code == '2'",
                         'gh issue list --label dead-entry', 'gh issue comment', 'gh issue create'):
            self.assertIn(fragment, self.link)

    def test_issue_body_python(self):
        snippet = self.link.split('> /tmp/body.md\n', 1)[1].split('\n          EOF', 1)[0]
        body = compile(textwrap.dedent(snippet), 'link-check.yml', 'exec')
        payload = dict(ok=3, soft=[{}], bad=[dict(name='甲', url=URL, code=404, error=None),
                                            dict(name='乙', url=URL, code=None, error='timeout')])
        reader = mock_open(read_data=json.dumps(payload))
        self.capture(exec, body, {'open': reader})
        reader.assert_called_once_with('/tmp/result.json')
        for phrase in (f'甲：{URL}（404）', f'乙：{URL}（timeout）', '正常 3 条', '未判死）1 条'):
            self.assertIn(phrase, self.out.getvalue())

    def test_render_triggers_and_diff_guard(self):
        workflow = (self.folder / 'render-readme.yml').read_text()
        for fragment in ('branches: [main]', '"data/entries.json"', '"scripts/render_readme.py"',
                         'contents: write', 'run: python3 scripts/render_readme.py',
                         'if git diff --quiet README.md', 'git add README.md'):
            self.assertIn(fragment, workflow)
