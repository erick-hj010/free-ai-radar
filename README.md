# free-ai-radar：免费 AI 额度雷达

一句话：**现在有哪些免费 AI 额度能领、要不要绑卡、还活着没、怎么领**——一份带实测日期和绑卡标注的清单，做成智能体技能，装上就能查。

免费清单网上很多，但一半已经死了，还没人标绑卡。这份清单每条都标：额度内容、绑卡与否（免绑卡/绑卡/付费订阅内含，如实标）、领取入口、核实日期、存活状态。拿不准的明说「未独立核实」，不编数字。

## 获取

```bash
git clone https://github.com/erick-hj010/free-ai-radar.git
cd free-ai-radar
```

或者用 skills CLI 装成智能体技能（一条命令装进你用的那个智能体，Muse、Codex、Gemini CLI、OpenCode、Cursor、Antigravity 等 20 多种都认）：

```bash
npx skills add erick-hj010/free-ai-radar
```

## 怎么用

有智能体：把本仓库链接发给它，说「查一下现在有哪些免绑卡的免费 AI 额度」，它会读 SKILL.md 并跑查询脚本。

没智能体：直接跑脚本（纯 Python 标准库，无依赖）：

```bash
python3 scripts/query.py              # 全部存活条目，免绑卡优先
python3 scripts/query.py --no-card    # 只看免绑卡
python3 scripts/query.py --card       # 只看绑卡类（大额试用都在这）
python3 scripts/query.py --cat API额度 # 按类型：API额度/算力/云服务/限时窗口/域名
python3 scripts/query.py --sort date  # 按核实日期新→旧
python3 scripts/query.py --json       # 机器可读输出
```

数据在 `data/entries.json`，机器可读，自己写脚本接也行。

## 当前条目（2026-12-11 更新，共 33 条）

| 名称 | 类型 | 绑卡 | 核实日期 | 入口 |
|---|---|---|---|---|
| Google AI Studio（Gemini API 免费档） | API额度 | 免绑卡 | 2026-12-08 | [入口](https://aistudio.google.com) |
| OpenRouter 免费模型 | API额度 | 免绑卡 | 2026-12-11 | [入口](https://openrouter.ai/models) |
| Hugging Face Spaces / ZeroGPU | 算力 | 免绑卡 | 2026-12-11 | [入口](https://huggingface.co/spaces) |
| Kaggle GPU | 算力 | 免绑卡 | 2026-12-11 | [入口](https://www.kaggle.com) |
| Cloudflare Workers / Pages / R2 免费档 | 云服务 | 免绑卡 | 2026-12-11 | [入口](https://www.cloudflare.com) |
| Altare 免费云 | 云服务 | 免绑卡 | 2026-12-11 | [入口](https://altare.cloud) |
| Enzonic 免费应用服 | 云服务 | 免绑卡 | 2026-12-08 | [入口](https://enzonic.com) |
| Tailscale 免费版 | 云服务 | 免绑卡 | 2026-12-07 | [入口](https://tailscale.com/pricing) |
| URnetwork 免费档 | 云服务 | 免绑卡 | 2026-12-08 | [入口](https://urnetwork.com) |
| Fish Audio s3-pro-free | API额度 | 免绑卡 | 2026-12-10 | [入口](https://fish.audio) |
| HeyGen Turbo Free 配音 | API额度 | 免绑卡 | 2026-12-08 | [入口](https://www.heygen.com) |
| 超算互联网 SCNet | API额度 | 免绑卡 | 2026-12-08 | [入口](https://www.scnet.cn) |
| Groq API 免费档 | API额度 | 免绑卡 | 2026-12-11 | [入口](https://console.groq.com) |
| Cerebras API 免费档 | API额度 | 免绑卡 | 2026-12-11 | [入口](https://cloud.cerebras.ai) |
| GitHub Models | API额度 | 免绑卡 | 2026-12-11 | [入口](https://github.com/marketplace/models) |
| 硅基流动 SiliconFlow | API额度 | 免绑卡 | 2026-12-11 | [入口](https://siliconflow.cn) |
| 智谱 GLM 免费模型 | API额度 | 免绑卡 | 2026-12-11 | [入口](https://open.bigmodel.cn) |
| 魔搭 ModelScope 免费推理 | API额度 | 免绑卡 | 2026-12-11 | [入口](https://modelscope.cn) |
| TRAE 中国版 MiniMax-M4 限免 | 限时窗口 | 免绑卡 | 2026-12-09 | [入口](https://forum.trae.cn/t/topic/610660) |
| Qoder MiniMax M4 每日免费 | 限时窗口 | 免绑卡 | 2026-12-09 | [入口](https://docs.qoder.com/events/minimax-m4-discount) |
| SubQ Savant 注册送 $15 | 限时窗口 | 免绑卡 | 2026-12-08 | [入口](https://subquadratic.ai) |
| Merry Shipmas 黑客松送 $100 OpenAI 额度 | 限时窗口 | 免绑卡 | 2026-12-08 | [入口](https://linux.do/t/topic/3321690) |
| Gemini Team Standard 免费试用一个月 | 限时窗口 | 绑卡未核实 | 2026-12-10 | [入口](https://linux.do/t/topic/3339198) |
| ChatGPT Plus 0 元试用一个月 | 限时窗口 | 绑卡 | 2026-12-10 | [入口](https://chatgpt.com) |
| ola.cv 免费 .cv 域名首年 | 域名 | 免绑卡 | 2026-12-09 | [入口](https://ola.cv) |
| netcup EOS 免费云 | 云服务 | 绑卡 | 2026-12-10 | [入口](https://www.netcup.com) |
| SandBase 免费 DeepSeek V4.1 Flash | API额度 | 免绑卡 | 2026-12-10 | [入口](https://www.nodeloc.com/t/121667) |
| 115 网盘周年庆免费空间 | 云服务 | 免绑卡 | 2026-12-11 | [入口](https://www.v2ex.com/t/1263466) |
| Apple TV+ 免费一个月 | 限时窗口 | 绑卡 | 2026-12-11 | [入口](https://linux.do/t/topic/3339870) |
| Codex 美加大学生 $100 额度 | 限时窗口 | 免绑卡 | 2026-12-10 | [入口](https://www.nodeloc.com/t/121650) |
| AWS 新用户赠金 | 云服务 | 绑卡 | 2026-12-10 | [入口](https://aws.amazon.com/free) |
| Google Cloud $300 试用赠金 | 云服务 | 绑卡 | 2026-12-08 | [入口](https://cloud.google.com/free) |
| Oracle Cloud Always Free | 云服务 | 绑卡 | 2026-12-10 | [入口](https://www.oracle.com/cloud/free) |

## 纪律

- 绑卡类如实标「绑卡」：大额试用金再肥，也先说清要绑卡、到期自动扣费，自己设好取消提醒。
- 中转站类条目只记公开信息并标风险：新站小额、勿囤余额；本仓库不收录任何公开 key。
- 条目过期就标失效或下架；核实日期就是保质期，超过一个月的条目领取前先自己确认。
- 免费额度是厂商的活动，随时可能改规则或关门；领到是赚到，领不到别上头。

## 参与

发现新羊毛、条目失效、绑卡口径变了，欢迎提 issue / PR：带上入口链接和你核实的日期即可。

MIT 许可证。
