#!/usr/bin/env python3
"""每日探活：检查 entries.json 所有入口链接 HTTP 状态。

只报硬失败（404/410/5xx/连接错误）；403/429 多为反爬，不算失效，
避免误报。输出 JSON 到 stdout，退出码 0=全活，2=有硬失败。
GitHub Action 据此开 Issue。
"""
import json, os, sys, urllib.request, urllib.error

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
UA = {"User-Agent": "Mozilla/5.0 (compatible; free-ai-radar-linkcheck/0.2)"}
SOFT = {401, 403, 405, 429}  # 反爬/需登录，不判死


def check(url):
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, headers=UA, method=method)
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status, None
        except urllib.error.HTTPError as e:
            if method == "HEAD":
                continue  # 不少站对 HEAD 返回 403/404/405，换 GET 再判
            return e.code, None
        except Exception as e:
            if method == "HEAD":
                continue
            return None, str(e)
    return None, "unreachable"


def main():
    with open(os.path.join(ROOT, "data", "entries.json"), encoding="utf-8") as f:
        data = json.load(f)
    bad, soft, ok = [], [], 0
    for e in data["entries"]:
        if e["status"] != "alive":
            continue
        code, err = check(e["url"])
        if code is not None and code < 400:
            ok += 1
        elif code in SOFT:
            soft.append({"name": e["name"], "url": e["url"], "code": code})
        else:
            bad.append({"name": e["name"], "url": e["url"], "code": code, "error": err})
    print(json.dumps({"ok": ok, "soft": soft, "bad": bad}, ensure_ascii=False, indent=2))
    return 2 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
