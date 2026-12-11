#!/usr/bin/env python3
"""免费 AI 额度雷达：查询 data/entries.json。
用法:
  python3 scripts/query.py                 # 全部存活条目（免绑卡优先）
  python3 scripts/query.py --no-card       # 只看免绑卡
  python3 scripts/query.py --card          # 只看绑卡类
  python3 scripts/query.py --cat API额度    # 按类型过滤
  python3 scripts/query.py --sort date     # 按核实日期新→旧
  python3 scripts/query.py --json          # 输出 JSON
"""
import argparse, json, os, sys
CARD = {"none": "免绑卡", "card": "绑卡", "paid": "付费订阅内含", "unknown": "绑卡未核实"}
def load():
    p = os.path.join(os.path.dirname(__file__), "..", "data", "entries.json")
    with open(p, encoding="utf-8") as f:
        return json.load(f)
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-card", action="store_true")
    ap.add_argument("--card", action="store_true")
    ap.add_argument("--cat")
    ap.add_argument("--sort", choices=["date", "card"], default="card")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--all", action="store_true", help="含已失效条目")
    a = ap.parse_args()
    data = load(); es = data["entries"]
    if not a.all: es = [e for e in es if e["status"] == "alive"]
    if a.no_card: es = [e for e in es if e["card"] == "none"]
    if a.card: es = [e for e in es if e["card"] == "card"]
    if a.cat: es = [e for e in es if e["cat"] == a.cat]
    if a.sort == "date": es.sort(key=lambda e: e["verified"], reverse=True)
    else: es.sort(key=lambda e: ({"none":0,"unknown":1,"card":2,"paid":3}[e["card"]], e["verified"]), reverse=False)
    if a.json:
        print(json.dumps(es, ensure_ascii=False, indent=2)); return
    print(f"数据更新：{data['updated']}｜命中 {len(es)} 条")
    for e in es:
        print(f"\n[{CARD[e['card']]}][{e['cat']}] {e['name']}")
        print(f"  额度：{e['quota']}")
        print(f"  入口：{e['url']}｜核实：{e['verified']}｜状态：{e['status']}")
        if e.get("note"): print(f"  注意：{e['note']}")
if __name__ == "__main__":
    main()
