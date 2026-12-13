# free-ai-radar：免费 AI 额度雷达

[简体中文](README.md) | [English](README.en.md) | [日本語](README.ja.md)

一句话：**现在有哪些免费 AI 额度能领、要不要绑卡、还活着没**——免绑卡速查表就在下面，装成智能体技能还能实时查、生成配置。

免费清单网上很多，但一半已经死了，还没人标绑卡。这份每条都标额度、绑卡与否、核实日期；拿不准的明说「未独立核实」，不编数字。绑卡大额区默认隔离，单独成表带风控标注。

装进你的智能体（Muse、Claude Code、Codex、Cursor、Gemini CLI 等都认）：

```bash
npx skills add erick-hj010/free-ai-radar
```

装完跟她说「查一下现在有哪些免绑卡的免费 AI 额度」就行，数据默认拉最新版。速查表在下面，不装也能直接看。

<!-- RADAR:START -->

## 免绑卡速查表（2026-12-13 更新，共 22 条）

| 名称 | 额度 | 类型 | 注意 | 核实日期 | 入口 |
|---|---|---|---|---|---|
| OpenRouter 免费模型 | 站内标 :free 的模型免费调用（有日限额，充值后限额提升） | API额度 | 注册免绑卡；免费模型清单经常轮换，以站内实时列表为准 | 2026-12-11 | [领取](https://openrouter.ai/models) |
| Groq API 免费档 | Llama 等开源模型免费层限速调用 | API额度 | 未独立核实最新限额，注册免绑卡为社区共识口径；核实日期为入口核实日，非限额实测日 | 2026-12-11 | [领取](https://console.groq.com) |
| Cerebras API 免费档 | 免费层高速推理限额调用 | API额度 | 未独立核实最新限额；核实日期为入口核实日，非限额实测日 | 2026-12-11 | [领取](https://cloud.cerebras.ai) |
| GitHub Models | GitHub 账号免费试用多家模型 API（限速） | API额度 | 未独立核实最新限额；旧入口 marketplace/models 已 404，2026-12-11 探活发现并修正；核实日期为入口核实日，非限额实测日 | 2026-12-11 | [领取](https://github.com/marketplace?type=models) |
| 硅基流动 SiliconFlow | 注册送体验额度，开源模型 API 聚合 | API额度 | 未独立核实最新赠额；国内平台须实名；核实日期为入口核实日，非限额实测日 | 2026-12-11 | [领取](https://siliconflow.cn) |
| 智谱 GLM 免费模型 | GLM-4-Flash 等小模型长期免费调用 | API额度 | 未独立核实最新免费清单；国内平台须实名；核实日期为入口核实日，非限额实测日 | 2026-12-11 | [领取](https://open.bigmodel.cn) |
| 魔搭 ModelScope 免费推理 | 免费推理 API 限额 + 公开 Space 体验 | API额度 | 未独立核实最新限额；国内平台须实名；核实日期为入口核实日，非限额实测日 | 2026-12-11 | [领取](https://modelscope.cn) |
| Fish Audio s3-pro-free | 免费 API 通道出 TTS 音频，API 余额为 0 时直调仍可出音频（实测） | API额度 | 配音须用导演台情绪标签；免费通道限额以站内为准；免费通道为实测口径，非官方长期承诺，随时可能关闭 | 2026-12-10 | [领取](https://fish.audio) |
| Google AI Studio（Gemini API 免费档） | Gemini 系列模型免费层限额调用（具体 RPM/RPD 以 AI Studio 官方限额页为准） | API额度 | 免绑卡开 key；免费档数据可能用于改进产品，敏感内容勿走；限额数字未逐项独立核实，不当承诺转述 | 2026-12-08 | [领取](https://aistudio.google.com) |
| HeyGen Turbo Free 配音 | 有限免费 TTS 通道（heygen-voice-1-turbo-free），克隆音色可用 | API额度 | 默认付费模型额度不足时走此通道；免费次数有限；免费通道为实测口径，非官方长期承诺，随时可能关闭 | 2026-12-08 | [领取](https://www.heygen.com) |
| 超算互联网 SCNet | 每日 30M Token（限指定模型）+ 新人 1 亿 Token + 新人每日 3 条免费视频生成 | API额度 | 须实名认证；每日额度锁客户端内、不能导出 key | 2026-12-08 | [领取](https://www.scnet.cn) |
| Codex 美加大学生 $100 额度 | 美加在读大学生认证后领 $100 Codex 额度 | 限时窗口 | [线索帖] 须学生身份认证，未独立核实；入口为社区帖，非官方页，领取前核对官方学生计划页 | 2026-12-10 | [领取](https://www.nodeloc.com/t/121650) |
| TRAE 中国版 MiniMax-M4 限免 | 2026-12-09 至 12-16 新注册账号登录桌面端限时免费使用 MiniMax-M4 | 限时窗口 | 官方社区帖核实；客户端内额度，不能导出 key | 2026-12-09 | [领取](https://forum.trae.cn/t/topic/610660) |
| SubQ Savant 注册送 $15 | 注册送 $15 credit，免费时段至 2026-12-13；4M 上下文推理模型 subq-savant-1.4 | 限时窗口 | 实测注册到账、全程未绑卡；官网地址以搜索 Subquadratic 为准；免费时段 2026-12-13 截止，今日最后一天 | 2026-12-08 | [领取](https://subquadratic.ai) |
| Merry Shipmas 黑客松送 $100 OpenAI 额度 | 2026-12-12 至 12-19 线上黑客松，报名参加者每人 $100 OpenAI API 额度，不抽奖不限名次 | 限时窗口 | 官网说法双源佐证；额度发放方式/到账截至核实日无人确认，带活口；活动 2026-12-12 至 12-19，报名后额度到账未确认 | 2026-12-08 | [领取](https://linux.do/t/topic/3321690) |
| Hugging Face Spaces / ZeroGPU | 免费账号 ZeroGPU 每日约 5 分钟 GPU 时长（实测口径），大量公开 Space 免费用 | 算力 | 免绑卡；ZeroGPU 时长按账号与时段浮动 | 2026-12-11 | [领取](https://huggingface.co/spaces) |
| Kaggle GPU | T4 x2 每周 30 小时 GPU + TPU 每周 20 小时（手机验证后） | 算力 | 免绑卡，需手机号验证；适合干净的训练/推理活 | 2026-12-11 | [领取](https://www.kaggle.com) |
| Cloudflare Workers / Pages / R2 免费档 | Workers 每日 10 万请求、Pages 免费托管、R2 10GB 存储等免费层 | 云服务 | Workers/Pages 免绑卡开户；R2 开通可能要求绑卡验证，以控制台提示为准；超额部分才计费，注意用量告警 | 2026-12-11 | [领取](https://www.cloudflare.com) |
| Altare 免费云 | 免费池约 4 GiB 内存 / 125% CPU / 20 GiB 盘的容器机，签到攒 Bolts 扩容 | 云服务 | 免绑卡；平台曾无公告清零免费 Bolts，领到当天花 | 2026-12-11 | [领取](https://altare.gg) |
| Enzonic 免费应用服 | 免费 Python/Node 应用容器（512MB/1核/1端口）或 Minecraft 服，面板每周访问续命 | 云服务 | 免绑卡实测领到；禁脚本保活/探针，落点自动分配不可指定 | 2026-12-08 | [领取](https://enzonic.com) |
| URnetwork 免费档 | 1 个在用托管住宅代理（HTTPS），位置可选国家/城市 | 云服务 | 免费档 2026-12 由 5 个代理降为 1 个；出口同城漂移，注册会话别拖长 | 2026-12-08 | [领取](https://ur.io) |
| Tailscale 免费版 | 6 个用户、个人设备不限量、50 个 tagged resources、每月 1000 分钟临时资源 | 云服务 | 官网定价页实核；组自己的内网够用 | 2026-12-07 | [领取](https://tailscale.com/pricing) |

## 绑卡区（默认隔离，共 6 条）

大额试用都在这，但要绑支付方式、可能到期自动扣费。先看风控标注再决定，虚拟卡用户慎入。

| 名称 | 额度 | 绑卡 | 风控标注 | 核实日期 | 入口 |
|---|---|---|---|---|---|
| Gemini Team Standard 免费试用一个月 | 官方团队版免费试用 1 个月，权益约等于 Google AI Pro | 绑卡未核实 | 绑卡要求未核实；试用转付费条款领取前看清 | 2026-12-10 | [领取](https://linux.do/t/topic/3339198) |
| ChatGPT Plus 0 元试用一个月 | 部分账号出现 0 元试用 Plus 1 个月资格 | 绑卡 | 须绑支付方式过验证；虚拟卡通过率未核实；试用到期自动扣费，提前取消 | 2026-12-10 | [领取](https://chatgpt.com) |
| netcup EOS 免费云 | 新云平台亲友测试免费机（社区实测有 4h16g 规格与测试额度说法） | 绑卡 | 注册验卡严格，虚拟卡基本过不了（实测死结）；需实体卡 | 2026-12-10 | [领取](https://www.netcup.com) |
| AWS 新用户赠金 | 新账号赠金（社区口径 $200 级别）+ Lightsail 等免费试用 | 绑卡 | 须绑卡验证，虚拟卡通过率未核实；超额真扣费，用量告警必开 | 2026-12-10 | [领取](https://aws.amazon.com/free) |
| Oracle Cloud Always Free | 永久免费 ARM 实例等 Always Free 资源 | 绑卡 | 注册验卡严格，国内卡通过率低；Always Free 超额资源会扣费 | 2026-12-10 | [领取](https://www.oracle.com/cloud/free) |
| Google Cloud $300 试用赠金 | 新用户 $300 试用赠金（Vertex AI 等服务有排除项） | 绑卡 | 须绑卡验证，虚拟卡/国内卡通过率未核实；试用转付费与超额扣费看清条款 | 2026-12-08 | [领取](https://cloud.google.com/free) |

## 边缘分类（非 AI 杂项，共 3 条）

| 名称 | 额度 | 绑卡 | 注意 | 核实日期 | 入口 |
|---|---|---|---|---|---|
| Apple TV+ 免费一个月 | 免费试用 1 个月，随时可取消 | 绑卡 | 绑卡类：Apple ID 试用通常须绑支付方式，到期前取消 | 2026-12-11 | [领取](https://linux.do/t/topic/3339870) |
| 115 网盘周年庆免费空间 | 周年庆活动免费领长期空间（规格以活动页为准） | 免绑卡 | [线索帖] 未独立核实到账规格，活动期有限，领取前看活动页 | 2026-12-11 | [领取](https://www.v2ex.com/t/1263466) |
| ola.cv 免费 .cv 域名首年 | 优惠码 HAXIN26 首单 0 元注册一年 .cv 域名，可托管 Cloudflare | 免绑卡 | 实测下单 $0、无绑卡无实名；续费 $10/年，自动续费开关记得关 | 2026-12-09 | [领取](https://ola.cv) |

<!-- RADAR:END -->

## 获取

```bash
npx skills add erick-hj010/free-ai-radar
```

一条命令装进你用的智能体（Muse、Codex、Gemini CLI、OpenCode、Cursor、Antigravity 等 20 多种都认）。或直接克隆：

```bash
git clone https://github.com/erick-hj010/free-ai-radar.git
```

## 怎么用

有智能体：把本仓库链接发给它，说「查一下现在有哪些免绑卡的免费 AI 额度」，它会读 SKILL.md 并跑查询脚本。数据默认从 GitHub 拉最新版（本地缓存 6 小时），装完不用手动更新；拉取失败会回退到仓内数据并明示来源与日期——回退数据可能过期，条目是否仍符合厂商当前政策以领取页为准。

没智能体：直接跑脚本（纯 Python 标准库，无依赖）：

```bash
python3 scripts/query.py                  # 默认只看免绑卡（远程最新数据）
python3 scripts/query.py --include-card   # 连绑卡区一起看（带风控标注）
python3 scripts/query.py --live           # 活体探针：OpenRouter 此刻的免费模型
python3 scripts/query.py --env openrouter # 生成 .env 配置片段，填 key 就能跑
python3 scripts/query.py --offline        # 强制本地数据
python3 scripts/query.py --json           # 机器可读输出
```

数据在 `data/entries.json`（单一数据源，上面的表格由它自动生成），自己写脚本接也行。入口链接每日由 GitHub Action（`.github/workflows/link-check.yml`）自动探活，只查链接可达性、不核额度政策。

## 纪律

- 绑卡类如实标「绑卡」并带风控标注（拒虚拟卡/到期自动扣费等）；默认查询不显示绑卡区，不拿绑卡冒充免费。
- 不收录灰色中转站、不收录任何公开 key；全仓无推广/返佣链接，入口全是官方或公开来源。
- 核实日期就是保质期；条目过期标失效或下架，超过一个月的领取前先自己确认。
- 免费额度是厂商的活动，随时可能改规则或关门；领到是赚到，领不到别上头。

## 参与

条目失效、绑卡口径变了、新羊毛：[提一个失效反馈 Issue](https://github.com/erick-hj010/free-ai-radar/issues/new?template=dead-entry.md)，带上入口链接和你核实的日期即可。PR 也欢迎，改 `data/entries.json` 后 README 表格会自动渲染。

MIT 许可证。
