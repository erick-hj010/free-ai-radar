import importlib.util
from pathlib import Path
import unittest
import contextlib, io
from unittest.mock import patch

SRC_DIR = Path(__file__).resolve().parents[1] / "scripts"


def load_module(name):
    spec = importlib.util.spec_from_file_location(name, SRC_DIR / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


query = load_module("query")
links = load_module("check_links")


class RadarEdgeTests(unittest.TestCase):
 def test_offline_load_uses_repository_data(self):
    data, source = query.load(offline=True)
    self.assertTrue(data["entries"])
    self.assertTrue(source.startswith("本地数据"))


 def test_live_probe_transport_failure_returns_one(self):
    with patch.object(query.urllib.request, "urlopen", side_effect=OSError("offline")):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(query.live_openrouter(), 1)
        self.assertIn("失败", output.getvalue())


 def test_link_check_falls_back_from_head_to_get(self):
    import urllib.error
    calls = []
    def fail_head(req, timeout):
        calls.append(req.get_method())
        if req.get_method() == "HEAD":
            raise urllib.error.HTTPError(req.full_url, 405, "no", {}, None)
        raise urllib.error.HTTPError(req.full_url, 404, "gone", {}, None)
    with patch.object(links.urllib.request, "urlopen", side_effect=fail_head):
        self.assertEqual(links.check("https://example.test"), (404, None))
    self.assertEqual(calls, ["HEAD", "GET"])
