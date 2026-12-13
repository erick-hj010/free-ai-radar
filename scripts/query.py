#!/usr/bin/env python3
"""免费 AI 额度雷达查询（v0.3）。

数据默认从 GitHub Raw 拉最新 entries.json（本地缓存 6 小时），
拉取失败回退到仓库内 data/entries.json 并明示数据日期——
装完 skill 不更新也不会查到一周前的死清单。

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
"""
import argparse, json, os, sys, time, urllib.request

REMOTE = "https://raw.githubusercontent.com/erick-hj010/free-ai-radar/main/data/entries.json"
CACHE_TTL = 6 * 3600
CARD = {"none": "免绑卡", "card": "绑卡", "paid": "付费订阅内含", "unknown": "绑卡未核实"}
UA = {"User-Agent": "free-ai-radar/0.3"}
CAT_ORDER = {"API额度": 0, "限时窗口": 1, "算力": 2, "云服务": 3, "域名": 4}


def local_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "entries.json")


def cache_path():
    base = os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache")
    return os.path.join(base, "free-ai-radar", "entries.json")


def load(offline=False, refresh=False):
    """返回 (data, 来源说明)。远程优先，缓存兜底，最后本地文件。"""
    if not offline:
        cp = cache_path()
        try:
            if not refresh and os.path.exists(cp) and time.time() - os.path.getmtime(cp) < CACHE_TTL:
                with open(cp, encoding="utf-8") as f:
                    return json.load(f), "远程数据缓存（6 小时内）"
        except Exception:
            pass
        try:
            req = urllib.request.Request(REMOTE, headers=UA)
            with urllib.request.urlopen(req, timeout=15) as r:
                raw = r.read()
            data = json.loads(raw.decode("utf-8"))
            try:
                os.makedirs(os.path.dirname(cp), exist_ok=True)
                with open(cp, "wb") as f:
                    f.write(raw)
            except Exception:
                pass
            return data, "远程最新数据（GitHub Raw）"
        except Exception as e:
            print(f"提示：远程数据拉取失败（{e}），回退本地数据。", file=sys.stderr)
    with open(local_path(), encoding="utf-8") as f:
        return json.load(f), "本地数据（可能不是最新）"


def live_openrouter(limit=0):
    """活体探针：OpenRouter 公开 models 接口，无需 key。"""
    url = "https://openrouter.ai/api/v1/models"
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=20) as r:
            models = json.load(r).get("data", [])
    except Exception as e:
        print(f"活体探针失败：OpenRouter 接口不可达（{e}）。稍后再试，或看 https://openrouter.ai/models")
        return 1

    def is_free(m):
        if m.get("id", "").endswith(":free"):
            return True
        p = m.get("pricing") or {}
        try:
            return float(p.get("prompt", 1) or 1) == 0 and float(p.get("completion", 1) or 1) == 0
        except (TypeError, ValueError):
            return False

    free = [m for m in models if is_free(m)]
    print(f"OpenRouter 实时探针：共 {len(models)} 个模型，其中免费 {len(free)} 个（{time.strftime('%Y-%m-%d %H:%M')} 拉取）")
    for m in sorted(free, key=lambda x: x["id"])[:limit or None]:
        ctx = m.get("context_length")
        print(f"  {m['id']}  上下文 {ctx:,}" if ctx else f"  {m['id']}")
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
            print(f"# 注：该服务为自有接口，非 OpenAI 兼容格式，按其官方文档调用")
        else:
            print(f"{var}_MODEL=在这里填模型名")
        print()
    print("# 把上面三行填好贴进 .env 即可；key 去入口注册领取，本仓库不提供任何 key。")
    return 0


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

    if a.live:
        return live_openrouter(a.limit)

    data, source = load(offline=a.offline, refresh=a.refresh)
    es = data["entries"]

    if a.env:
        return env_template(es, a.env)

    if not a.all:
        today = time.strftime("%Y-%m-%d")
        es = [e for e in es if e["status"] == "alive" and not (e.get("expires") and e["expires"] < today)]
        if not a.edge:
            es = [e for e in es if not e.get("edge")]
    # 绑卡默认隔离：默认只出免绑卡
    if a.card:
        es = [e for e in es if e["card"] in ("card", "unknown")]
    elif not a.include_card:
        es = [e for e in es if e["card"] == "none"]
    if a.cat:
        es = [e for e in es if e["cat"] == a.cat]
        if not es and not a.edge:
            print(f"提示：「{a.cat}」在当前过滤下 0 条，可加 --edge（含边缘分类）或 --include-card 再试。", file=sys.stderr)
    if a.sort == "date":
        es.sort(key=lambda e: e["verified"], reverse=True)
    else:
        order = {"none": 0, "unknown": 1, "card": 2, "paid": 3}
        es.sort(key=lambda e: (order[e["card"]], CAT_ORDER.get(e["cat"], 9),
                               [-ord(c) for c in e["verified"]]))

    if a.json:
        print(json.dumps({"updated": data["updated"], "source": source, "count": len(es), "entries": es}, ensure_ascii=False, indent=2))
        return 0
    print(f"数据更新：{data['updated']}（{source}）｜命中 {len(es)} 条")
    if not a.include_card and not a.card:
        print("（默认只显示免绑卡；绑卡大额区加 --include-card 查看）")
    for e in es:
        print(f"\n[{CARD[e['card']]}][{e['cat']}] {e['name']}")
        print(f"  额度：{e['quota']}")
        print(f"  入口：{e['url']}｜核实：{e['verified']}｜状态：{e['status']}" + (f"｜截止：{e['expires']}" if e.get("expires") else ""))
        if e.get("base_url"):
            print(f"  API 地址：{e['base_url']}（--env 可生成配置片段）")
        if e.get("risk"):
            print(f"  风控：{e['risk']}")
        if e.get("note"):
            print(f"  注意：{e['note']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
