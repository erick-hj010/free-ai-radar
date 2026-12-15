#!/usr/bin/env python3
"""免费 AI 额度雷达查询（v0.3）。

数据默认从 GitHub Raw 拉最新 entries.json（本地缓存 6 小时），
拉取失败回退到仓库内 data/entries.json 并明示数据日期——
远程拉取失败时回退本地数据并明示来源与日期，不保证条目仍符合厂商当前政策。

用法:
  python3 scripts/query.py                  # 默认：只看免绑卡存活条目（绑卡区默认隔离）
  python3 scripts/query.py --include-card   # 连绑卡区一起看（带风控标注）
  python3 scripts/query.py --card           # 只看绑卡类
  python3 scripts/query.py --cat API额度     # 按类型过滤
  python3 scripts/query.py --edge           # 含边缘分类（非 AI 杂项）
  python3 scripts/query.py --offline        # 强制用本地数据，不联网
  python3 scripts/query.py --live           # 活体探针：实时列 OpenRouter 当前免费模型
  python3 scripts/query.py --env openrouter # 输出该 API 条目的 .env 配置片段模板
  python3 scripts/query.py --sort date      # 按核实日期新→旧
  python3 scripts/query.py --json           # 机器可读输出
  python3 scripts/query.py --all            # 含已失效/已过期与边缘条目
  python3 scripts/query.py --refresh        # 绕过缓存拉取远程数据
  python3 scripts/query.py --live --limit 5 # 最多列出 5 个免费模型
"""
import argparse
import json
import os
import sys
import tempfile
import time
import urllib.request

REMOTE = "https://raw.githubusercontent.com/erick-hj010/free-ai-radar/main/data/entries.json"
CACHE_TTL = 6 * 3600
CARD = {"none": "免绑卡", "card": "绑卡", "paid": "付费订阅内含", "unknown": "绑卡未核实"}
UA = {"User-Agent": "free-ai-radar/0.3"}
CAT_ORDER = {"API额度": 0, "限时窗口": 1, "算力": 2, "云服务": 3, "域名": 4}
CARD_ORDER = {"none": 0, "unknown": 1, "card": 2, "paid": 3}


def local_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "entries.json")


def cache_path():
    base = os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache")
    return os.path.join(base, "free-ai-radar", "entries.json")


def parse_data(raw):
    """将 JSON 文本或字节解码为雷达数据。"""
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8")
    return json.loads(raw)


def load_file(path):
    """从本地 JSON 文件加载雷达数据。"""
    with open(path, encoding="utf-8") as f:
        return parse_data(f.read())


REQUIRED_ENTRY_FIELDS = ("name", "cat", "quota", "card", "url", "verified", "status")


def valid_data(data):
    """远程/缓存数据采信前的结构校验。

    不只查 entries 是列表：条目字段缺失/类型错误会在过滤、排序、格式化时
    崩掉整次查询，脏远程数据应在此被拒并回退本地，而不是采信后抛栈。
    """
    if not isinstance(data, dict) or not isinstance(data.get("entries"), list):
        return False
    if not isinstance(data.get("updated"), str):
        return False
    for e in data["entries"]:
        if not isinstance(e, dict):
            return False
        if any(not isinstance(e.get(k), str) for k in REQUIRED_ENTRY_FIELDS):
            return False
        if e["card"] not in CARD:
            return False
        if e.get("expires") is not None and not isinstance(e["expires"], str):
            return False
        if e.get("env_prefix") is not None and not isinstance(e["env_prefix"], str):
            return False
    return True


def load(offline=False, refresh=False):
    """返回 (data, 来源说明)。远程优先，缓存兜底，最后本地文件。"""
    if not offline:
        cp = cache_path()
        try:
            if not refresh and os.path.exists(cp) and time.time() - os.path.getmtime(cp) < CACHE_TTL:
                cached = load_file(cp)
                if valid_data(cached):
                    return cached, "远程数据缓存（6 小时内）"
        except Exception:
            pass
        try:
            req = urllib.request.Request(REMOTE, headers=UA)
            with urllib.request.urlopen(req, timeout=15) as r:
                raw = r.read()
            data = parse_data(raw)
            if not valid_data(data):
                raise ValueError("远程数据结构无效")
            try:
                os.makedirs(os.path.dirname(cp), exist_ok=True)
                fd, tmp = tempfile.mkstemp(dir=os.path.dirname(cp), prefix=".entries-", suffix=".tmp")
                try:
                    with os.fdopen(fd, "wb") as f:
                        f.write(raw)
                    os.replace(tmp, cp)
                except Exception:
                    try:
                        os.unlink(tmp)
                    except OSError:
                        pass
                    raise
            except Exception:
                pass
            return data, "远程最新数据（GitHub Raw）"
        except Exception as e:
            print(f"提示：远程数据拉取失败（{e}），回退本地数据。", file=sys.stderr)
    return load_file(local_path()), "本地数据（可能不是最新）"


def live_openrouter(limit=0):
    """活体探针：OpenRouter 公开 models 接口，无需 key。"""
    url = "https://openrouter.ai/api/v1/models"
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=20) as r:
            models = json.load(r).get("data", [])
            if not isinstance(models, list):
                raise ValueError("接口返回的 data 不是列表")
    except Exception as e:
        print(f"活体探针失败：OpenRouter 接口不可达（{e}）。稍后再试，或看 https://openrouter.ai/models")
        return 1

    def is_free(m):
        if not isinstance(m, dict) or not isinstance(m.get("id"), str):
            return False
        if m["id"].endswith(":free"):
            return True
        p = m.get("pricing") or {}
        if not isinstance(p, dict):
            return False
        def price(key):
            v = p.get(key, 1)
            return 1 if v is None or v == "" else v
        try:
            return float(price("prompt")) == 0 and float(price("completion")) == 0
        except (TypeError, ValueError):
            return False

    free = [m for m in models if is_free(m)]
    print(f"OpenRouter 实时探针：共 {len(models)} 个模型，其中免费 {len(free)} 个（{time.strftime('%Y-%m-%d %H:%M')} 拉取）")
    for m in sorted(free, key=lambda x: x["id"])[:limit or None]:
        ctx = m.get("context_length")
        print(f"  {m['id']}  上下文 {ctx:,}" if isinstance(ctx, int) and ctx else f"  {m['id']}")
    print("注：免费模型有日限额，清单实时轮换，以上为此刻接口返回。")
    return 0


def env_template(entries, keyword):
    kw = keyword.lower()
    hits = [e for e in entries if kw in e["name"].lower() and e.get("base_url")]
    if not hits:
        cands = [e["name"] for e in entries if e.get("base_url")]
        print(f"没找到带 API 地址、名称含「{keyword}」的条目。可生成配置的条目：")
        for c in cands:
            print(f"  {c}")
        return 1
    for e in hits:
        var = e.get("env_prefix") or "".join(
            ch if ch.isascii() and ch.isalnum() else "_"
            for ch in e["name"].split("（")[0].split()[0]).upper().strip("_") or "API"
        print(f"# {e['name']}（{CARD[e['card']]}，核实 {e['verified']}）入口：{e['url']}")
        print(f"{var}_API_KEY=sk-在这里填你领到的key")
        print(f"{var}_BASE_URL={e['base_url']}")
        if e.get("api_style") == "proprietary":
            print("# 注：该服务为自有接口，非 OpenAI 兼容格式，按其官方文档调用")
        else:
            print(f"{var}_MODEL=在这里填模型名")
        print()
    print("# 把上面的配置行填好贴进 .env 即可；key 去入口注册领取，本仓库不提供任何 key。")
    return 0


def filter_expired(entries, today):
    """保留存活且未过期条目；只生成新列表，不改写输入。"""
    return [e for e in entries if e["status"] == "alive" and not (e.get("expires") and e["expires"] < today)]


def filter_entries(entries, *, include_all=False, edge=False, card_only=False,
                   include_card=False, category=None):
    """按 CLI 规则过滤条目，返回新列表。"""
    result = list(entries)
    if not include_all:
        if not edge:
            result = [e for e in result if not e.get("edge")]
    if card_only:
        result = [e for e in result if e["card"] in ("card", "unknown")]
    elif not include_card:
        result = [e for e in result if e["card"] == "none"]
    if category:
        result = [e for e in result if e["cat"] == category]
    return result


def sort_entries(entries, sort="card"):
    """按日期或默认卡种/分类/日期顺序排序，返回新列表。"""
    result = list(entries)
    if sort == "date":
        result.sort(key=lambda e: e["verified"], reverse=True)
    else:
        result.sort(key=lambda e: (CARD_ORDER[e["card"]], CAT_ORDER.get(e["cat"], 9),
                                   [-ord(c) for c in e["verified"]]))
    return result


def format_json(data, source, entries):
    return json.dumps({"updated": data["updated"], "source": source,
                       "count": len(entries), "entries": entries}, ensure_ascii=False, indent=2)


def format_text(data, source, entries, *, include_card=False, card_only=False):
    lines = [f"数据更新：{data['updated']}（{source}）｜命中 {len(entries)} 条"]
    if not include_card and not card_only:
        lines.append("（默认只显示免绑卡；绑卡大额区加 --include-card 查看）")
    for e in entries:
        lines.extend((f"\n[{CARD[e['card']]}][{e['cat']}] {e['name']}",
                      f"  额度：{e['quota']}",
                      f"  入口：{e['url']}｜核实：{e['verified']}｜状态：{e['status']}" +
                      (f"｜截止：{e['expires']}" if e.get("expires") else "")))
        if e.get("base_url"):
            lines.append(f"  API 地址：{e['base_url']}（--env 可生成配置片段）")
        if e.get("risk"):
            lines.append(f"  风控：{e['risk']}")
        if e.get("note"):
            lines.append(f"  注意：{e['note']}")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-card", action="store_true", help="只看免绑卡（默认行为）")
    ap.add_argument("--include-card", action="store_true", help="连绑卡区一起显示")
    ap.add_argument("--card", action="store_true", help="只看绑卡类")
    ap.add_argument("--cat")
    ap.add_argument("--edge", action="store_true", help="含边缘分类（非 AI 杂项）")
    ap.add_argument("--offline", action="store_true", help="强制本地数据")
    ap.add_argument("--live", action="store_true", help="实时探针：OpenRouter 当前免费模型")
    ap.add_argument("--env", metavar="关键词", help="输出匹配 API 条目的 .env 配置片段")
    ap.add_argument("--sort", choices=["date", "card"], default="card")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--all", action="store_true", help="含已失效/已过期与边缘条目（绑卡隔离仍生效）")
    ap.add_argument("--refresh", action="store_true", help="绕过 6 小时缓存，强制拉远程最新数据")
    ap.add_argument("--limit", type=int, default=0, help="--live 时最多列几条")
    a = ap.parse_args()
    if a.limit < 0:
        ap.error("--limit 必须为非负整数")
    if a.offline and a.live:
        ap.error("--offline 与 --live 不能同时使用（--live 必然联网）")
    if a.no_card and (a.include_card or a.card):
        ap.error("--no-card 与 --include-card/--card 不能同时使用（只看免绑卡就单用 --no-card 或不加参数）")

    if a.live:
        return live_openrouter(a.limit)

    data, source = load(offline=a.offline, refresh=a.refresh)
    entries = data["entries"]
    if a.env:
        return env_template(entries, a.env)

    if not a.all:
        entries = filter_expired(entries, time.strftime("%Y-%m-%d"))
    entries = filter_entries(entries, include_all=a.all, edge=a.edge,
                             card_only=a.card, include_card=a.include_card,
                             category=a.cat)
    if a.cat and not entries and not a.edge:
        print(f"提示：「{a.cat}」在当前过滤下 0 条，可加 --edge（含边缘分类）或 --include-card 再试。", file=sys.stderr)
    entries = sort_entries(entries, a.sort)
    if a.json:
        print(format_json(data, source, entries))
        return 0
    print(format_text(data, source, entries, include_card=a.include_card, card_only=a.card))
    return 0


if __name__ == "__main__":
    sys.exit(main())
