import copy
import json
from unittest.mock import patch

from radar_case import RadarCase, TODAY, URL, data, entry


class Markdown(RadarCase):
    def test_esc(self):
        for value, wanted in [('a|b\nc', 'a｜b c'), ('', ''), (0, '0'), (None, 'None')]:
            self.assertEqual(self.render.esc(value), wanted)

    def test_table(self):
        columns = [('标题', str.upper), ('长度', len)]
        self.assertEqual(self.render.table(['a|\n', 'b'], columns),
                         '| 标题 | 长度 |\n|---|---|\n| A｜  | 3 |\n| B | 1 |')

    def test_empty_table(self):
        self.assertEqual(self.render.table([], [('列', str)]), '| 列 |\n|---|')

    def test_empty_sections(self):
        output = self.render.render(data())
        self.assertEqual(output.count('共 0 条'), 2)
        self.assertNotIn('边缘分类', output)

    def test_expiration(self):
        output = self.render.render(data(entry('past', expires='2026-12-12'), entry('now', expires=TODAY),
                                         entry('future', expires='2026-12-14'), entry('dead', status='dead')))
        self.assertIn('共 2 条', output)
        self.assertIn('| now |', output)
        self.assertIn('| future |', output)
        self.assertNotIn('past', output)
        self.assertNotIn('dead', output)

    def test_groups_and_fallbacks(self):
        output = self.render.render(data(entry('free', note='a|b\nc'), entry('maybe', card='unknown'),
            entry('trial', card='card', risk='扣费'), entry('extra', edge=True, card='unknown')))
        main, card, edge_section = output.split('## ')[1:]
        self.assertIn(f'| free | 免费 | API额度 | a｜b c | 2026-12-10 | [领取]({URL}) |', main)
        self.assertIn('共 2 条', card)
        self.assertIn('| maybe | 免费 | 绑卡未核实 | 未核实 |', card)
        self.assertIn('| trial | 免费 | 绑卡 | 扣费 |', card)
        self.assertNotIn('extra', card)
        self.assertIn('| extra | 免费 | 绑卡未核实 |  |', edge_section)

    def test_sort_stable_without_mutation(self):
        dataset = data(entry('misc', cat='新类'), entry('cloud', cat='云服务'), entry('first'),
                       entry('second'), entry('new', verified=TODAY))
        original = copy.deepcopy(dataset)
        output = self.render.render(dataset)
        names = [line.split(' | ')[0][2:] for line in output.splitlines() if '[领取]' in line]
        self.assertEqual(names, ['new', 'first', 'second', 'cloud', 'misc'])
        self.assertEqual(dataset, original)

    def test_replace_preserve_and_no_rewrite(self):
        prefix, suffix = '开头\n' + self.render.START, self.render.END + '\n尾部\n'
        self.readme.write_text(prefix + 'obsolete' + suffix)
        self.assertEqual(self.cli(script='render_readme.py'), 0)
        self.assertIn('已更新', self.out.getvalue())
        self.assertEqual(self.readme.read_text(), prefix + '\n\n' + self.render.render(data(entry())) + '\n\n' + suffix)
        with patch.object(self.render, 'open', wraps=open, create=True) as files:
            self.assertEqual(self.capture(self.render.main), 0)
            self.assertEqual(len(files.call_args_list), 2)
            self.assertTrue(all(attempt.args[1:] == () for attempt in files.call_args_list))
        self.assertIn('无变化', self.out.getvalue())

    def test_missing_markers(self):
        for text in ('', self.render.START, self.render.END, 'plain'):
            self.readme.write_text(text)
            self.assertEqual(self.cli(script='render_readme.py'), 1)
            self.assertIn('缺少 RADAR', self.err.getvalue())
            self.assertEqual(self.readme.read_text(), text)

    def test_missing_readme(self):
        with self.assertRaises(FileNotFoundError):
            self.render.main()

    def test_invalid_data_leaves_readme(self):
        self.readme.write_text('original')
        self.local.write_text('{')
        with self.assertRaises(json.JSONDecodeError):
            self.render.main()
        self.assertEqual(self.readme.read_text(), 'original')

    def test_write_denied(self):
        text = self.render.START + self.render.END
        self.readme.write_text(text)

        def read_only(path, mode='r', **kwargs):
            if mode == 'w':
                raise PermissionError('denied')
            return open(path, mode, **kwargs)

        with patch.object(self.render, 'open', read_only, create=True), self.assertRaises(PermissionError):
            self.render.main()
        self.assertEqual(self.readme.read_text(), text)

    def test_reversed_markers(self):
        self.readme.write_text(self.render.END + self.render.START)
        self.assertEqual(self.capture(self.render.main), 1)
