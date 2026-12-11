---
name: free-ai-radar
description: 查询当前可领的免费 AI 额度/免费云资源：默认只出免绑卡条目（绑卡区默认隔离），每条带额度、绑卡标注、风控标注、领取入口、核实日期与存活状态；还能实时探 OpenRouter 免费模型、生成 .env 配置片段。用户问免费 API 额度、免费模型、免费 GPU/服务器、羊毛、试用金、要不要绑卡时使用。
---

# free-ai-radar：免费 AI 额度雷达

一句话：查「现在有哪些免费 AI 额度能领、要不要绑卡、还活着没、怎么领」，数据带核实日期与绑卡标注。

本文件写给执行者：任何有 shell 和文件读写能力的智能体都能照此执行；人也可以直接跑脚本。

## 怎么查

查询脚本 `scripts/query.py`（纯标准库）。**数据默认从 GitHub Raw 拉最新版**（本地缓存 6 小时，拉不到回退仓库内 `data/entries.json` 并明示日期），装完不用手动更新：

```bash
python3 scripts/query.py                  # 默认：只看免绑卡存活条目
python3 scripts/query.py --include-card   # 连绑卡区一起看（带风控标注）
python3 scripts/query.py --card           # 只看绑卡类
python3 scripts/query.py --live           # 活体探针：OpenRouter 此刻的免费模型清单
python3 scripts/query.py --env openrouter # 生成 .env 配置片段（填 key 就能跑）
python3 scripts/query.py --cat API额度     # 按类型过滤
python3 scripts/query.py --edge           # 含边缘分类（非 AI 杂项）
python3 scripts/query.py --offline        # 强制本地数据
python3 scripts/query.py --json           # 机器可读
```

不在仓库目录时，先 `git clone https://github.com/erick-hj010/free-ai-radar.git`，或直接读远程数据 https://raw.githubusercontent.com/erick-hj010/free-ai-radar/main/data/entries.json。

用户问「现在哪个免费模型能用」优先跑 `--live` 给实时结果；问「怎么接进我的代码」跑 `--env <关键词>` 给配置片段。

## 回答纪律（重要）

- **绑卡默认隔离**：默认只推免绑卡条目；绑卡条目只在用户明确要看大额试用、或额度确实大时才提，且必须明说须绑支付方式、试用到期可能自动扣费，并转述条目的风控标注（拒虚拟卡/需实体卡等）。不要为了好看把绑卡说成免绑卡。标「绑卡未核实」的要说明未核实、领取前看清条款。
- **核实日期就是保质期**：转述时带上核实日期与数据来源（远程最新/本地）；超过一个月的条目提醒用户领取前先确认还活着。标「未独立核实」的额度数字不要当承诺转述。
- **不收录灰色中转站、不提供任何公开 key**；配置片段里的 key 一律占位，由用户去官方入口注册领取。
- 领取动作（注册、填表、绑卡）由用户本人决定；智能体只提供入口与步骤说明，不替用户绑卡或填支付信息。
- 条目失效/新羊毛：引导用户提失效反馈 Issue（仓库 .github/ISSUE_TEMPLATE），带入口链接与核实日期。
