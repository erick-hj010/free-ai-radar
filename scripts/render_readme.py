#!/usr/bin/env python3
"""从 data/entries.json（单一数据源）生成 README 速查表区段。

README.md 中 <!-- RADAR:START --> 与 <!-- RADAR:END --> 之间为生成区，
重复运行幂等。GitHub Action 在 entries.json 变更时自动跑本脚本。
"""
import json, os, sys, time
CAT_ORDER = {"API额度": 0, "限时窗口": 1, "算力": 2, "云服务": 3, "域名": 4}

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
START, END = "<!-- RADAR:START -->", "<!-- RADAR:END -->"


def esc(s):
    return str(s).replace("|", "｜").replace("\n", " ")


def table(entries, cols):
    head = "| " + " | ".join(c[0] for c in cols) + " |"
    sep = "|" + "|".join("---" for _ in cols) + "|"
    rows = ["| " + " | ".join(esc(c[1](e)) for c in cols) + " |" for e in entries]
    return "\n".join([head, sep] + rows)


def render(data):
    today = time.strftime("%Y-%m-%d")
    es = [e for e in data["entries"] if e["status"] == "alive" and not (e.get("expires") and e["expires"] < today)]
    es.sort(key=lambda e: (CAT_ORDER.get(e["cat"], 9), [-ord(c) for c in e["verified"]]))
    main = [e for e in es if e["card"] == "none" and not e.get("edge")]
    card = [e for e in es if e["card"] in ("card", "unknown") and not e.get("edge")]
    edge = [e for e in es if e.get("edge")]
    out = []
    out.append(f"## 免绑卡速查表（{data['updated']} 更新，共 {len(main)} 条）")
    out.append("")
    out.append(table(main, [
        ("名称", lambda e: e["name"]),
        ("额度", lambda e: e["quota"]),
        ("类型", lambda e: e["cat"]),
        ("注意", lambda e: e.get("note", "")),
        ("核实日期", lambda e: e["verified"]),
        ("入口", lambda e: f"[领取]({e['url']})"),
    ]))
    out.append("")
    out.append(f"## 绑卡区（默认隔离，共 {len(card)} 条）")
    out.append("")
    out.append("大额试用都在这，但要绑支付方式、可能到期自动扣费。先看风控标注再决定，虚拟卡用户慎入。")
    out.append("")
    out.append(table(card, [
        ("名称", lambda e: e["name"]),
        ("额度", lambda e: e["quota"]),
        ("绑卡", lambda e: "绑卡" if e["card"] == "card" else "绑卡未核实"),
        ("风控标注", lambda e: e.get("risk", "未核实")),
        ("核实日期", lambda e: e["verified"]),
        ("入口", lambda e: f"[领取]({e['url']})"),
    ]))
    if edge:
        out.append("")
        out.append(f"## 边缘分类（非 AI 杂项，共 {len(edge)} 条）")
        out.append("")
        out.append(table(edge, [
            ("名称", lambda e: e["name"]),
            ("额度", lambda e: e["quota"]),
            ("绑卡", lambda e: {"none": "免绑卡", "card": "绑卡", "unknown": "绑卡未核实"}[e["card"]]),
            ("注意", lambda e: e.get("note", "")),
            ("核实日期", lambda e: e["verified"]),
            ("入口", lambda e: f"[领取]({e['url']})"),
        ]))
    return "\n".join(out)


def main():
    with open(os.path.join(ROOT, "data", "entries.json"), encoding="utf-8") as f:
        data = json.load(f)
    readme_path = os.path.join(ROOT, "README.md")
    with open(readme_path, encoding="utf-8") as f:
        readme = f.read()
    if START not in readme or END not in readme or readme.index(START) > readme.index(END):
        print("README.md 缺少 RADAR 标记区段（或标记顺序颠倒）", file=sys.stderr)
        return 1
    pre, rest = readme.split(START, 1)
    _, post = rest.split(END, 1)
    new = pre + START + "\n\n" + render(data) + "\n\n" + END + post
    if new == readme:
        print("README 已是最新，无变化")
    else:
        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(new)
        print("README 速查表已更新")
    return 0


if __name__ == "__main__":
    sys.exit(main())
