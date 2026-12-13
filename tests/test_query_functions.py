import importlib.util
import json
import pathlib
import tempfile
import unittest


MODULE_PATH = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "query.py"
SPEC = importlib.util.spec_from_file_location("radar_query", MODULE_PATH)
query = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(query)


class QueryFunctionsTest(unittest.TestCase):
    def setUp(self):
        self.entries = [
            {"name": "new free", "status": "alive", "expires": "2099-01-01", "edge": False,
             "card": "none", "cat": "API额度", "verified": "2026-12-10", "quota": "q", "url": "u"},
            {"name": "old free", "status": "dead", "card": "none", "cat": "算力", "verified": "2026-12-01"},
            {"name": "edge card", "status": "alive", "edge": True, "card": "card", "cat": "域名", "verified": "2026-12-12"},
            {"name": "expired", "status": "alive", "expires": "2026-01-01", "card": "none", "cat": "API额度", "verified": "2026-12-09"},
        ]

    def test_parse_data_accepts_text_and_bytes(self):
        self.assertEqual(query.parse_data('{"a": 1}'), {"a": 1})
        self.assertEqual(query.parse_data(b'{"a": 1}'), {"a": 1})

    def test_load_file_reads_local_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / "data.json"
            path.write_text('{"entries": []}', encoding="utf-8")
            self.assertEqual(query.load_file(path), {"entries": []})

    def test_filter_expired_preserves_alive_future_entries(self):
        result = query.filter_expired(self.entries, "2026-12-13")
        self.assertEqual([entry["name"] for entry in result], ["new free", "edge card"])
        self.assertEqual(len(self.entries), 4)

    def test_filter_entries_default_and_overrides(self):
        default = query.filter_entries(self.entries)
        self.assertEqual([entry["name"] for entry in default], ["new free", "old free", "expired"])
        card = query.filter_entries(self.entries, card_only=True, edge=True)
        self.assertEqual([entry["name"] for entry in card], ["edge card"])
        all_categories = query.filter_entries(self.entries, include_all=True, include_card=True,
                                               category="API额度")
        self.assertEqual([entry["name"] for entry in all_categories], ["new free", "expired"])

    def test_sort_entries_date_and_card_order(self):
        by_date = query.sort_entries(self.entries, "date")
        self.assertEqual(by_date[0]["name"], "edge card")
        by_card = query.sort_entries(self.entries)
        self.assertEqual([entry["name"] for entry in by_card[:2]], ["new free", "expired"])
        self.assertEqual(self.entries[0]["name"], "new free")

    def test_format_json(self):
        data = {"updated": "2026-12-13"}
        formatted = json.loads(query.format_json(data, "local", self.entries[:1]))
        self.assertEqual(formatted["count"], 1)
        self.assertEqual(formatted["entries"][0]["name"], "new free")

    def test_format_text(self):
        text = query.format_text({"updated": "2026-12-13"}, "local", self.entries[:1])
        self.assertIn("数据更新：2026-12-13（local）｜命中 1 条", text)
        self.assertIn("[免绑卡][API额度] new free", text)
        self.assertIn("（默认只显示免绑卡；绑卡大额区加 --include-card 查看）", text)


if __name__ == "__main__":
    unittest.main()
