# 测试

纯标准库离线测试（Python 3.11+），HTTP 全部模拟，不联网：

```bash
python3 -B -m unittest discover -s tests -v
```

覆盖 query.py（加载/缓存/过滤/探针/env 模板/CLI）、check_links.py、
render_readme.py、entries.json 数据结构与 README 快照一致性。
快照类用例固定在 2026-12-13 数据版本；数据更新后请复核
test_repository.py 的分组计数与日期断言。
