# Grok Bot 完整使用指南（2026 图文版）

> 在线精美版：[https://xianyu110.github.io/grokbot/](https://xianyu110.github.io/grokbot/)

> 更新日期：2026-12-26  
> 适用：想从 0 把 Grok Bot 用到「能定时交作业」的人  
> 依据优先：[官方文档 docs.grok.com/grok-bot](https://docs.grok.com/grok-bot/overview)；资格与价格以 [x.ai/bot](https://x.ai/bot) / App 内账单为准  
> 截图来源：Flavio Copes 实机教程、awesome-grok-bot 公开实录、官方文档页；截图已收录于本仓库 `docs/assets/`

<!-- AUTO-SYNC:START -->
## 自动同步的 Grok Bot 教程资源库

![每日自动同步](https://img.shields.io/badge/%E6%AF%8F%E6%97%A5%E8%87%AA%E5%8A%A8%E5%90%8C%E6%AD%A5-09%3A30%20JST-22d3ee)

当前收录 **117** 条有效资源：官方文档与指南 **53** 条 · 精选 GitHub 仓库 **16** 个 · 自动发现仓库 **40** 个 · 社区网站 **8** 个。

每天 09:30（日本时间 JST，北京时间 08:30）自动同步、去重并检查链接，有变更时直接更新本页和在线网站。

[完整资源目录](docs/awesome-index.md) · [在线资源目录](https://grokbotai.asia/awesome-index.html)

| 精选资源 | Stars | 最后更新（JST） | 简介 |
| --- | ---: | --- | --- |
| [Grok Bot 概览](https://docs.grok.com/grok-bot/overview) | — | — | 介绍 Grok Bot 的基本能力，以及 Bot 共享的持久云端电脑。 |
| [KinGao294/grok-bot-orange-book](https://github.com/kingao294/grok-bot-orange-book) | 202 | 2026-08-24 | 中文《Grok Bot 橙皮书》，讲解 AI 团队分工、Routine、审批和节省额度。 |
| [unicodef1wn/grokbot-field-notes](https://github.com/unicodef1wn/grokbot-field-notes) | 752 | 2026-09-20 | 根据官方团队直播整理的英文实战手册，涵盖工程、营销、Bot 角色和常见错误。 |
| [sit-in/awesome-grokbot-playbooks](https://github.com/sit-in/awesome-grokbot-playbooks) | 530 | 2026-12-27 | 以中文为主的配方库，按输入、步骤、提示词和产出整理用法，并标注验证情况。 |
| [RongleCat/awesome-grok-bot](https://github.com/ronglecat/awesome-grok-bot) | 535 | 2026-10-10 | 铁柱AGI 维护的中英日三语导航，汇总官方资源、教程、案例和扩展工具。 |
| [RongleCat/grok-bot-learn](https://github.com/ronglecat/grok-bot-learn) | 23 | 2026-12-05 | 25 章中文学习站源码，涵盖记忆、额度、备份以及飞书和微信接入。 |
| [AIPMAndy/grok-bot-handbook](https://github.com/aipmandy/grok-bot-handbook) | 8 | 2026-12-19 | 带练习验收的中文系统教程，包含任务指令、故障诊断和七天上手计划。 |
<!-- AUTO-SYNC:END -->

---

![封面](docs/assets/grok-bot-guide-cover-2026.png)

---

## 先看结论（30 秒）

**Grok Bot ≠ grok.com 聊天，也 ≠ Grok Build。**  
它是一支跑在**云端电脑**上的 AI 同事：能登录网站、点界面、写文件、定时干活；你合上笔记本，它还在跑。

| 产品 | 一句话 |
|------|--------|
| Grok 聊天 | 问答与生成 |
| Grok Build | 写代码的 CLI / coding agent |
| **Grok Bot** | **有电脑的 AI 同事**：登录、操作、定时、协作 |

**还没开通？** 见 [第 3 章 · 怎么订阅与开通](#3-怎么订阅与开通)。

**需要 API 调用？** 用 [TryAllAPI](https://tryallapi.com) 一个 Key 调用 Grok 4.7 / GPT-6.3 Astra / Claude Opus 5.6 等 278 个模型（OpenAI 兼容，Base URL `https://tryallapi.com/v1`）；各模型的实测介绍见 [全模型实测汇总](https://xianyu110.github.io/tryallapi-hub/)。

**2026 年 12 月新功能速览（分批推送，以客户端实际显示为准）：**

- **Point and Chat**（12-11 / 12-18 / 12-20）：macOS 可指屏提问，选择以 chip 留在草稿，发送后可继续用其他应用。
- **Slack / Teams 深度协作**（12-18 / 12-20）：Slack 线程 `@Bot`、私信、读取其他 Bot 上下文并派活；Teams 频道可监听全部帖子。
- **聊天内构建并发布 Web App**（12-14）：带托管、数据库、登录与分享权限，上线前做安全检查。
- **Skill 与背景知识升级**（12-14 / 12-18）：个人 Bot 也能保存 Skill；Skill 可附带文件、编辑历史与 Roll back，无需开云电脑即可读取；可长期保留背景资料。
- **Routine 升级**（12-14 / 12-15）：Outlook 新邮件触发、Code Mode 更快更省 token、手机端 `Add routine` 与 Run history。
- **语音与多端入口**（12-15 / 12-18 / 12-22）：回复 `Read aloud`、Apple Watch App、iMessage、CarPlay。
- **消费与审批**（12-11 / 12-12 / 12-16）：聊天内购物车、`pay now, auto approve`、餐厅一键订座、活动一键购票；消费类动作务必留在审批边界内。
- **计算机管理**（12-09 / 12-14 / 12-20）：拖拽隐藏 Bot、`Erase computer`、X Premium 获得 Bot computer 与 routines（以账号显示为准）。

完整变更见 [官方更新日志](https://grok.com/product/bot/changelog)。

**最稳的用法只有一条链：**

```text
窄职责 Bot → 手动跑通一次 → 存成 Skill → Test run → 再开 Routine
```

外发、付款、删数据、改生产：**永远放在审批后面。**  
多 Bot **不是**安全隔离——它们共用一台云电脑的登录与文件。

---

## 目录

1. [10 分钟上手](#1-10-分钟上手)
2. [它是什么、和谁不一样](#2-它是什么和谁不一样)
3. [怎么订阅与开通](#3-怎么订阅与开通)
4. [资格、平台与隐私](#4-资格平台与隐私)
5. [安装与登录](#5-安装与登录)
6. [核心概念](#6-核心概念)
7. [创建 Bot 与写好 Profile](#7-创建-bot-与写好-profile)
8. [怎么下任务](#8-怎么下任务)
9. [云端电脑与本机电脑](#9-云端电脑与本机电脑)
10. [Plugins / 连接器](#10-plugins--连接器)
11. [文件与交付物](#11-文件与交付物)
12. [Skill · Teach · Routine](#12-skill--teach--routine)
13. [审批与安全](#13-审批与安全)
14. [多 Bot、群聊与分享](#14-多-bot群聊与分享)
15. [场景 Prompt 模板](#15-场景-prompt-模板)
16. [界面速查与排错](#16-界面速查与排错)
17. [FAQ](#17-faq)
18. [附录：来源与图床链接](#18-附录来源与图床链接)

---


---

## 1. 10 分钟上手

按这个顺序做，比先读完所有概念更有用。

### Step 1 · 装好并登录

从 [x.ai/bot](https://x.ai/bot) 下载桌面端（macOS / Windows / Linux），用 **Cursor 账号**登录。组织账号走 SSO。

![产品页](docs/assets/flavio-product-page.jpg)

*产品 / 下载入口*

![登录](docs/assets/flavio-sign-in-screen.jpg)

*首屏：Sign in with Cursor*

![授权](docs/assets/flavio-account-authorization.jpg)

*浏览器里确认授权的那个账号*

macOS：打开 dmg，拖进 Applications。

![安装](docs/assets/flavio-macos-installer.jpg)

### Step 2 · 只建一个窄职责 Bot

`New` 或 `Cmd/Ctrl+N` → **Create new Bot** → 改 Profile。

- **Name**：方便辨认即可  
- **Title**：一句话岗位  
- **Description**：写清结果、来源、禁止事项、审批边界  

![创建 Bot](docs/assets/flavio-create-first-bot.jpg)

![Profile](docs/assets/flavio-blog-pulse-role.jpg)

*把「怎么干」写进描述，把「本周干什么」留给消息*

### Step 3 · 用 5 要素下一单真活

1. Outcome：完成什么  
2. Sources：用哪些 App / 网站 / 文件  
3. Constraints：不能做什么  
4. Deliverable：交什么格式  
5. Review point：停在哪等你  

桌面也可用听写（`Cmd/Ctrl+D`）或语音对话。先要**草稿 / 审查清单**，不要一上来就让它外发。

![首次跑通](docs/assets/flavio-blog-pulse-first-run.jpg)

### Step 4 · 需要登录时接管电脑

对话里打开 **Computer**（界面或仍写 Agent Computer）→ Take over → 自己完成密码 / 2FA / CAPTCHA → I'm done 交还。  
**密码不要贴进聊天。**

![Agent Computer](docs/assets/11-datacamp-agent-computer.png)

*Agent Computer：看它在点什么、卡在哪*

### Step 5 · 跑通后再 Skill → Routine

手动结果满意 → 让它存 Skill → `/` 再测一次 → 建 Routine → **先 Test run 盯完整场** → 再启用定时。

![Plugins](docs/assets/flavio-plugins.jpg)

*有插件就优先连插件*

![Routine](docs/assets/flavio-daily-routine.jpg)

*Routine：日程、指令、Test run、历史*

![交付](docs/assets/flavio-blog-pulse-morning-report.jpg)

*好交付物：结构化、带源链接、查不到就明说*

---

## 2. 它是什么、和谁不一样

官方定位：Bot 像你一样登录并使用工具；在持久云端电脑上把活干完；只在需要判断或审批时回来找你。

### 和普通聊天助手差在哪

1. **有云端电脑**（浏览器、文件、终端）  
2. **关本机也继续跑**  
3. **命名 Bot 有持久角色与记忆**  
4. **Connector / 浏览器双通道**  
5. **Skill + Routine** 把流程固化  
6. **多 Bot 可并行交接**（仍共用一台电脑）  
7. **可从 X tag `@bot` 派活**（地区有限；结果在 App）
8. **Point and Chat**（12 月）：指屏把 Bot 指向任意内容提问或派活，聊天保持置顶
9. **聊天内构建并发布 Web App**（12 月）：托管 / 数据库 / 登录一步到位，带 Publish card 与安全检查
10. **Slack / Teams 深度协作**（12 月）：在常用办公频道里直接 `@Bot` 协作

![桌面界面](docs/assets/10-datacamp-app.png)

*桌面端对话界面示例（DataCamp 教程截图）*

---

## 3. 怎么订阅与开通

Grok Bot 本身挂在 **Cursor / SuperGrok** 资格上，按官方路径订阅并登录即可。

### 3.1 官方路径（原厂）

1. 打开 [x.ai/bot](https://x.ai/bot) 或 Cursor / SuperGrok 定价页  
2. 订阅符合资格的套餐（官方：付费个人 Cursor 计划、Cursor Teams；或关联个人 SuperGrok / Plus / Heavy；具体以 [x.ai/bot](https://x.ai/bot) 为准）  
3. 用该 Cursor 账号登录 Grok Bot 桌面 / 手机 App  
4. 在 App 内 **Usage & Billing** 确认已开通、周额度是否到账  

适合：有外卡、能直连官方支付、希望账号完全自有。

若从 SuperGrok 接入：`Usage & Billing → Link SuperGrok`（界面可能写 Link SuperGrok Heavy），确认周额度后回到第 1 章「10 分钟上手」。

## 4. 资格、平台与隐私

> 订阅下单步骤见上一章。本章补充官方名单、平台与隐私门槛。

### 资格（会变，以账号为准）

官方当前表述：

- **每一档付费个人 Cursor 计划**，以及 **Cursor Teams**
- 或把个人 **SuperGrok / SuperGrok Plus / SuperGrok Heavy** 关联到 Cursor 账号

**实操：打开 [x.ai/bot](https://x.ai/bot) 或 App 内 Usage & Billing，以你账号显示为准。**

常见计费形态：每周内含用量 + 符合条件时可按需超额（按实际服务模型计费）；同时有 Cursor 与 SuperGrok 时，官方称用额度更高的一侧。

### 平台

| 平台 | 支持 |
|------|------|
| macOS | Apple silicon / Intel |
| Windows | x64 / Arm64 |
| Linux | x64 / Arm64：`.deb` / `.rpm` / AppImage |
| iPhone | iOS 18+ |
| Android | 9+（以 FAQ 为准） |
| iPad | iPadOS 18+（与 iPhone 同用 iOS App） |
| Apple Watch | iPhone 1.31.0+ 配套 App，支持表盘 complication（12-15） |

早期文章写「无 Linux 客户端」的，已过时。

2026 年 12 月还新增 **iMessage**（可直接短信或群聊 Bot，12-22）与 **Apple CarPlay**（车内语音派活，12-18），以设备与账号实际可用性为准。

### 隐私硬门槛

Grok Bot **需要云端数据存储**。Cursor 若仍是 **Legacy Privacy Mode**，必须先改设置，否则起不来。

---

## 5. 安装与登录

### 下载

[x.ai/bot](https://x.ai/bot) 选对应系统。Linux 在 More downloads。

### 登录

1. Get started / Sign In with Cursor  
2. 浏览器完成认证  
3. 回到 App  

首次引导会问常用工具——**只影响推荐，不会自动连上工具**。云电脑在后台准备。

### 两类更新（别搞混）

| 更新什么 | 入口 |
|----------|------|
| **App** | Settings → Updates → Check for Updates |
| **云电脑** | Settings → Computer → **Update Bot's Computer**（尽量保留持久文件与登录） |
| **不可达时** | 错误态里的 **Recover**（不在 Settings） |
| **清空重来** | Settings → Computer → **Erase computer**（12-20，清空云电脑、从全新状态开始） |
| **最后手段** | **Reset Bot's Computer**（可能丢未同步工作） |

更 App ≠ 重置云电脑。

![官方 Get started](docs/assets/02-get-started.png)

---

## 6. 核心概念

```text
你（审批 / 2FA / 接管）
        │
        ▼
   Grok Bot App ── Bot A / Bot B / 群聊
        │
        ▼
  一台账号级云端电脑
  （/workspace · Cookie · 终端凭证 · Plugins）
        │
   Skill（怎么做） + Routine（何时做）
```

| 名词 | 含义 |
|------|------|
| Bot | 有名字、职责、对话、记忆的持久 Agent |
| Cloud computer | 账号级共享云 VM |
| Plugin / Connector | 结构化接入服务（MCP 等） |
| Skill | 「怎么做」的可复用说明书 |
| Routine | 「何时做」：定时或事件 |
| Auto Review | 自动审查；可 Ask first / Allow automatically |
| Teach a task | 演示一遍生成 Skill 草稿（约 ≤10 分钟） |

![官方 Overview](docs/assets/01-overview.png)

---

## 7. 创建 Bot 与写好 Profile

账号上限约：**50 个 Bot + 群聊合计**。

### 何时新建

工作有独立的目标、工具集、风格、审批边界或周期 → 就该单独一个 Bot。  
「万能助手」通常上下文乱、难复用。

### 创建步骤

1. `New` / `Cmd/Ctrl+N` → Create new Bot  
2. Edit Profile：名字、title、描述、头像  
3. 用一单具体任务开聊  

### Profile vs 消息

| 放进描述（长期） | 放进消息（本单） |
|------------------|------------------|
| 审批边界、输出风格、禁止事项 | 本周目标、名单、附件 |
| 「未经批准绝不外发」 | 「给这 12 个客户写草稿」 |

描述模板：

> Own the weekly account-health review. Pull product usage and support signals, flag churn/expansion evidence, produce a linked watch list. **Never contact a customer or change an account without approval.**

经验：若描述写得像「立刻开工」，Bot 可能一创建就跑——可加一句「把 profile 当 standing context，等单独消息再开始」。

### 固定 / 隐藏 / 复制 / 删除

- **Pin**：钉在侧栏  
- **Hide**：从列表隐藏，**不**暂停 Routine；12-09 起可直接拖到 **Hidden Bots** 隐藏、拖回列表显示  
- **Duplicate**：复制 profile / Skill / Routine；不复制聊天与记忆  
- **Delete**：删对话与其 Routine；**共享电脑上的文件与登录可能仍在**  

侧栏常见删除：右键 Bot → Delete。

![官方 Bots](docs/assets/04-bots.png)

---

## 8. 怎么下任务

### 五要素（官方建议）

Outcome · Sources · Constraints · Deliverable · Review point

### 五分钟练习（无需登录）

> Summarize this document in five bullets. List every date, decision, and open question separately. Cite section for each item. Do not change the source file.

### 需要登录仪表盘时

> Open our analytics dashboard and compare this week's new-user activation with the previous four weeks. Identify the largest step-level change and draft an investigation plan with chart links. Do not change dashboards. Ask me to sign in if needed.

### 六级用法心法

1. 先装好  
2. 先连**一个**日常插件  
3. **一个窄职责**，不是一整份 JD  
4. **先建审批，再给自主权**  
5. 稳定后再 Routine  
6. **第一次定时任务盯完整场**

**语音与朗读补充（12 月）：** 回复菜单提供 **Read aloud / Stop reading**；语音通话可切换声音、语言与语速，显示通话记录与文字稿（仅单聊，不支持群聊；手机来电或 FaceTime 接管时会结束通话）。

---

## 9. 云端电脑与本机电脑

### 共享规则（安全关键）

账号下所有 Bot **共用一台云电脑**：Cookie、`/workspace`、CLI 凭证都共享。  
**不要把「多个 Bot」当成安全边界。**

每个 Bot 有独立屏幕，可并行操作；但**同一 Bot 同时只能跑一个 computer-use**。屏幕隔离 ≠ 安全隔离。

![官方 Computer](docs/assets/03-computer-and-apps.png)

### 观看与接管

- 打开 Computer 看实时操作  
- 关预览 / 关本机 **不停**云端工作  
- 密码、Passkey、2FA、CAPTCHA、支付 → **接管完成，再交还**  
- 出现 Secret Request 就在卡片里填，不要贴进聊天  
- 全屏计算机的退出快捷键可在 **Settings → General → Input** 选择（双按 Option/Alt、双按 Control 或 Shift+Escape，12-16）  
- 受信任 CA 证书在 **Settings → Computer → Trusted CA certificates** 管理（12-08）  

### 工作区

- 持久文件放 `/workspace`，文件夹命名清晰  
- Update / Recover 通常保留持久状态；**Reset 慎用**  

### 本机电脑

Settings → General → Bot → **Execution on Local Computer**（已注册本机后也可在 Settings → Computer → Computers 按机设置）  
默认建议 Ask / Never；没有明确本机需求就别开 Always。

---

## 10. Plugins / 连接器

**有 Connector 就优先用 Connector**（比点网页稳、往往更省用量）。

1. 侧栏 **Connect apps**（或 Settings → Plugins）→ Add  
2. 浏览器授权  
3. 聊天里 `@` 挂接 Connector / Bot / Routine；`/` 引用 Skill  

12-20 起，在消息框输入 `@` + 应用名也能找到**尚未连接**的应用并直接点 **Connect**。12 月新增 OneNote、Microsoft Dynamics 365 Sales、QuickBooks、Google Search Console、Outlook 等连接器，以 **Connect apps** 内实际列表为准。

Connector **账号级共享**，不是某个 Bot 私有。

**读 X 不必先连账号：** Bot 可只读搜索公开帖、账号发帖、引用 / 转发、话题计数与趋势；私信、书签、主页时间线等需装 **X plugin** 并登录。

事件触发（Slack / GitHub 等）可能走 **Cursor 账号集成**，与 Plugins 里的同名插件不一定是同一条连接——以客户端提示为准。监听规则要窄。

实操：只连当前工作流需要的；能只读就先只读；定期审查；不用了就卸插件并在源服务 revoke。

![授权流实录](docs/assets/01-grok-build-auth.png)

*云电脑授权流：用户通常只需点「允许」*

---

## 11. 文件与交付物

### 附件（桌面）

- 一次最多 **6** 个  
- 文档 / 图 / 音频 ≤ **25 MB**；视频 ≤ **200 MB**  
- 加密或怪格式可先转 PDF / CSV / 文本  

说明每个附件角色，例如：「PDF 是政策原文，表格是本月流水；对账后另存新表，勿改原件。」

### 卡片化交付（12 月）

聊天内可直接出现交互卡片：购物车与结账、餐厅推荐与一键 **Reserve**、附近活动一键购票、航班搜索与选座、**Spending / Balances / Transactions** 财务卡片、**Holdings** 持仓卡片等。卡片化让结果更易核对，但**付款、下单、预订仍应留在审批边界内**。

### 可审查结果

重要工作让它分开写：

1. 事实  
2. 假设  
3. 已完成动作  
4. 等待审批  
5. 未决问题  

并要求源链接、截图、时区时间戳、action log。  
**会变的事实**放 `/workspace` 文件，不要只塞进「记忆」。

---

## 12. Skill · Teach · Routine

![官方 Skills & Routines](docs/assets/05-skills-routines.png)

### Skill vs Routine

| | Skill | Routine |
|--|-------|---------|
| 回答 | **怎么做** | **何时做** |
| 内容 | 步骤、校验、输出、审批点 | 归属 Bot、日程/事件、缺数据策略 |
| 复用 | 跨 Bot（可能需启用） | 绑在某一个 Bot |

### 好 Skill 写清 6 件事

何时用 · 输入与权限 · 顺序 · 如何校验 · 返回什么 · 什么必须审批

保存示例：

> Save the process we just used as a skill called “Weekly account health.” Include sources, risk definitions, output format, and “customer contact always needs approval.”

`/` 引用；看不到就去 Settings → Plugins → **Yours** 给当前 Bot 启用。  
**手动跑通再保存**；Skill 要窄。

**12 月更新：** 个人 Bot 无需团队也能学习并保存 Skill，Bot 的 **Library** 会列出已保存的 Skill；Skill 可附带文件（可编辑、查看编辑历史、**Roll back**，Bot 无需开启云电脑即可读取）；你也可以给 Bot 提供长期保留的背景资料（链接 / 文件 / 文本），并可随时移除。团队场景下可将私有 Skill **Publish** 给队友，并用 **Sync** 推送后续修改。

### Teach a task

1. 一对一对话 + 电脑视图 → Teach a task  
2. 先说目标，再演示（≤ 约 10 分钟，不录麦）  
3. 审草稿，补失败处理与审批边界  
4. 换一组输入测试后再排程  

没有该按钮时：用文字让它根据刚完成的任务写 Skill。

### Routine

创建示例：

> Every weekday at 8:00 AM, run the Daily customer-risk skill against the current account list. Post a linked watch list here. Do not contact customers. If source data is unavailable, report failure instead of using old data.

事件触发示例：

> When `#customer-escalations` has a ticket link and “needs repro,” reproduce in staging and post a repro pack here. Never post back to Slack without approval.

管理：Bot → **View conversation details** → **Routines**  
上限：每 Bot 约 **50** 条；每条保留约 **20** 次历史；日程间隔至少约 **5 分钟**。删除不可撤销。  
**隐藏 Bot 不会停 Routine。** 长时间未打开 App 时，产品可能询问是否继续跑 Routine，无应答则暂停。

**12 月更新：** Outlook 新邮件到达可立即触发 Routine；Routine 转入 **Code Mode**（执行更快、复杂任务更省 token）；手机端可在 Bot 资料页点 **Add routine** 创建，并在 **Run history** 查看 Running / Succeeded / Failed；Team Bot 的 Routine 可设置「仅我」或「所有有权限的人」使用。频繁触发（每小时、繁忙 Slack 频道）会很快耗尽周额度，先收窄触发条件再考虑提高额度。

![Routine DataCamp](docs/assets/12-datacamp-routine.png)

**Test run 会做真事**——用安全输入，写操作仍放审批后。

可信清单：

- [ ] 先自动化准备 / 草稿  
- [ ] 外发 / 购买 / 删除 / 发布 / 改生产 → 审批  
- [ ] 无数据 / 过期数据策略写死  
- [ ] 源系统变更后重测  

![交接实录](docs/assets/02-handover.png)

*好的交接：先摸结构，再主动说明缺什么权限*

---

## 13. 审批与安全

![官方 Approvals](docs/assets/06-approvals-security.png)

### 在请求里设边界

> Reconcile campaign data and draft a budget change. Do not change the campaign or message the agency. Ask for approval after showing current vs proposed vs expected impact.

明确要求审批：发消息、发布、付款、删除、改权限、改生产、接受条款。  
**审批管的是拟议动作，撤销不了已经做完的事。**

### Auto Review

Settings → General → Auto-review  

- **Ask first**：匹配就停，等你批  
- **Allow automatically**：自动审查未另拦才放行  
- 同时命中时 **Ask first 优先**  
- 无人值守触发的审批卡约 **10 分钟**过期；过期动作不会执行  

写窄规则；避免「浏览器里什么都允许」。

**12 月消费与审批补充：**

- 在聊天里回复 `yes` 即可批准**单个**待处理审批卡（与点 Yes / Pay 等价）。
- 聊天内购物车支持 **Checkout**；可在聊天中开关购买自动审批，或用 `pay now, auto approve` 立即批准订单。
- 餐厅订座、活动购票、一键下单等新能力默认应要求审批；**Do Not Call** 名单受保护，团队管理员可关闭 **Phone calls** 开关。
- Gmail / Outlook 草稿默认需要审查；文件在草稿生成后发生变动时不会发送，会重新打开卡片。
- Bot 主动发出的邮件（如 Routine 触发）始终以草稿等待审批。

### 回收权限

1. 暂停 / 删除 Routine  
2. 浏览器登出  
3. 卸插件并 revoke  
4. 清 `/workspace` 敏感文件  
5. 隐藏或删除 Bot  

最小权限：少连工具、先只读、高后果永远审批。

---

## 14. 多 Bot、群聊与分享

### 组队

1. 先让一个 Bot 端到端负责一个结果  
2. 出现稳定专家职责再加第二个  
3. 交接需要可见时再开群聊  
4. 对外动作统一审批  

群聊规模社区常见约 **2–6** 个 Bot（以客户端为准）。

**Slack / Teams 协作（12 月）：** 在任意 Slack 线程 `@Bot`，你自己的 Bot 会以自身名称和头像回复；也可私信 `@Bot` 一对一聊天。`@Bot` 可读取你其他 Bot 的工作上下文，并把任务交给最合适的 Bot；多人同线程 `@Bot` 时各自获得自己的 Bot。Teams 频道中的 Bot 可听取频道全部帖子，经所有者 / 管理员批准后，channel routine 可在未提及 Bot 的帖子上运行。Team Bot 也可共享给同组织的其他团队或整个组织。

### 分享

Share → **Create template** → Copy link（Public 或 Team-only）→ 对方在 x.ai 预览后 **Add to Grok Bot**。  
对方得到**配置副本**，得不到你的电脑、登录、聊天。  
侧栏 **Marketplace** 也可导入别人的 Bot 模板。  
分享前去掉密钥、内网 URL、客户数据。

![运营实录](docs/assets/03-keys-and-meetup.png)

![对外投稿](docs/assets/04-small-site-promo.png)

---

## 15. 场景 Prompt 模板

来源：[官方 Use cases](https://docs.grok.com/grok-bot/use-cases)。套路一律：**只读准备 → 你审查 → 再加批准动作 / Routine**。

![官方 Use cases](docs/assets/07-use-cases.png)

**Sales Outbound**  
> Research the 25 accounts in this CRM view. Score vs ICP and intent, find up to 3 contacts each, draft email/LinkedIn in the attached style. Skip active sequences. **Return a review list; do not send or enroll.**

**Talent Scout**  
> Find 20 candidates for this role. Exclude anyone already in ATS, explain evidence, draft outreach in my voice. **Do not contact anyone.**

**Paid Media**  
> Pull spend/performance by campaign vs budget and target CAC; recommend reallocations with numbers; draft a Slack update. **Do not change budgets or send.**

**Expense Manager**  
> Build this week's expense summary vs policy; match receipts; flag exceptions; draft one follow-up per owner. **Do not send or change reimbursements.**

**Product Performance**  
> Investigate checkout latency since yesterday's release. Review dashboards/traces; return a short write-up with screenshots and links. Separate facts from hypotheses. **Do not change production.**

**Bug Reproduction**  
> Reproduce this bug in staging with a fresh test account. Return steps, expected vs actual, screenshots, environment notes. **No production customer data.**

**Account Health**  
> Rank portfolio accounts by usage, support, renewal, stakeholder activity. Evidence + why it matters + next step. **Do not contact customers or edit CRM.**

**Chief of Staff**  
> Digest activity since yesterday across approved channels vs this priority doc. Each item: source, why it matters, next step, whether I owe a decision. **Do not send messages or change meetings.**

### 固化成 Bot 的 7 步

1. 职责 / 系统 / 格式 / 边界写进描述  
2. 安全范围跑真任务  
3. 改到可审查  
4. 存 Skill  
5. 换输入再测  
6. 写清失败策略再建 Routine  
7. 对外动作永远审批  

### 可直接用的中文开场

```text
你是我的「周报助理」。
规则：
1) 只用我批准的来源；每条必须带源链接
2) 分开写：事实 / 推断 / 需要我决策的事项
3) 不要发送消息、不要改日历、不要改生产
4) 源不可用就报告失败，禁止用过期缓存凑数
先根据下一条消息的「本周优先事项」出草稿，然后停下等我确认；
确认后再谈是否做成每周一 9:00 的 Routine。
```

---

## 16. 界面速查与排错

### 常用入口

| 想做的事 | 入口 |
|----------|------|
| 新建 Bot | New / `Cmd/Ctrl+N` |
| 改 Profile | Bot actions → Edit Profile |
| 看云电脑 | 对话里打开 Computer / Bot's computer |
| 装插件 | Connect apps / Settings → Plugins |
| 管 Routine | View conversation details → Routines |
| Auto-review | Settings → General → Auto-review（Ask first / Allow automatically） |
| 本机执行 | Settings → General → Bot → Execution on Local Computer |
| 用量 | Usage & Billing |
| 更 App | Check for Updates |
| 更云电脑 | Update Bot's Computer |
| 清空云电脑 | Settings → Computer → Erase computer（12-20，慎用） |
| 指屏提问 | macOS 菜单栏 / 快捷键 → Point and Chat（12-11） |
| 回复朗读 | 回复菜单 → Read aloud（12-18） |
| 隐藏 Bot | 拖到 Hidden Bots / 拖回列表（12-09） |
| 手机加 Routine | Bot 资料页 → Add routine / Run history（12-15） |
| 更新日志 | 账户菜单 → Changelog（12-08） |

单 Bot 信息：点聊天标题里的名字（或 `Cmd+Shift+I`）。

### 排错（先做破坏性最小的）

![官方 Troubleshooting](docs/assets/08-troubleshooting.png)

**登录失败**  
保持 App 打开 → 确认浏览器登录成功 → 手动切回 → 再试 → 查资格 / Legacy Privacy Mode。

**电脑一直 Starting**  
等几分钟 → Retry → 重启 App → 更 App → Update Bot's Computer。

**电脑 Unreachable**  
Retry → 重启 → Recover → Update → **最后才 Reset**。

**Bot 卡住**  
看状态与电脑视图（登录 / CAPTCHA / 审批）→ 短指令纠正 → `Stop now` → 查用量。

**网站反复登录**  
接管登录并完成 2FA → 确认已登录页加载完 → 让它从当前页继续。

**插件认证失败**  
Plugins 页重认证 → 对账号授权 → 组织变量是否缺失 → revoke 后重连。

**Routine 没跑**  
是否启用、时区、归属 Bot、插件认证、源是否可达、用量是否暂停；事件触发再核对频道 / 仓库 / 规则。

联系支持前收集：App 版本、OS、错误原文、Bot/Routine 名、时间与时区、conversation ID。**不要**附带密码或 OTP。

---

## 17. FAQ


**怎么开通 Grok Bot？**  
见 [第 3 章](#3-怎么订阅与开通)，按官方 Cursor / SuperGrok 路径订阅并登录。


**关电脑还能干活吗？**  
能。工作在云端。

**每个 Bot 一台电脑吗？**  
否。一账号一台共享云电脑。

**Skill 和 Routine？**  
Skill = 怎么做；Routine = 何时做。先测 Skill。

**能演示给它看吗？**  
Teach a task 可用时可以（约 10 分钟上限）。

**什么必须审批？**  
高风险动作与 Auto-review 规则；密码类走电脑接管。

**删除 Bot 会清登录吗？**  
不会自动清共享 Session / 文件。

**隐藏会停 Routine 吗？**  
不会。

**能在 X 上 @bot 派活吗？**  
可以（见 [Tag @bot on X](https://docs.grok.com/grok-bot/tag-on-x)）：在帖子或回复里 tag `@bot`，主 Bot 接任务，`@bot` 公开短回确认。需把 X 账号连到 Grok 账号，且**不是所有地区**可用。结果在 Grok Bot App 对话里，不在 X 长文回复。

**能语音下任务吗？**  
能。桌面 `Cmd/Ctrl+D` 听写；也可 Start voice chat。手机用 Start dictation / voice chat。

**2026 年 12 月新增了哪些值得用的能力？**  
见 [先看结论 · 12 月新功能速览](#先看结论30-秒)。重点：Point and Chat、Slack / Teams 协作、聊天内发布 Web App、Skill 附带文件与 Roll back、Outlook 邮件触发 Routine、Read aloud、Apple Watch / iMessage / CarPlay、聊天内购物车与一键订座。分批推送，以客户端实际显示为准。

**能在 Slack / Teams 里直接用 Bot 吗？**  
可以（12 月更新）：Slack 线程 `@Bot` 或私信 `@Bot` 会调用你自己的 Bot，并可读取其他 Bot 的上下文派活；Teams 频道 Bot 可监听全部帖子（channel routine 需管理员批准）。

**能让它订餐、买票或下单吗？**  
能，12 月已支持餐厅一键 **Reserve**、附近活动一键购票、聊天内购物车与结账。建议先设置好 Auto Review 与审批边界，再用 `pay now, auto approve` 等口令控制自动购买，避免误扣费。

**模型能自选吗？**  
通常无模型下拉，由产品路由（官方：Cursor 管理选型，无面向用户的模型选择器；用量统计可看到实际服务模型）。近期产品更新可能把部分任务路由到更强模型（社区/公开讨论常提到 Opus 级等），**不以本教程宣称固定可用某一模型名**——以 App 内用量与官方说明为准。

---

## 18. 附录：来源与图床链接

### 官方

- https://docs.grok.com/grok-bot/overview  
- https://docs.grok.com/grok-bot/get-started  
- https://docs.grok.com/grok-bot/computer-and-apps  
- https://docs.grok.com/grok-bot/bots  
- https://docs.grok.com/grok-bot/skills-routines-and-automations  
- https://docs.grok.com/grok-bot/files-and-results  
- https://docs.grok.com/grok-bot/use-cases  
- https://docs.grok.com/grok-bot/approvals-security-and-privacy  
- https://docs.grok.com/grok-bot/faq  
- https://docs.grok.com/grok-bot/troubleshooting  
- https://docs.grok.com/grok-bot/tag-on-x  
- https://docs.grok.com/grok-bot/mobile  
- https://docs.grok.com/grok-bot/security  
- https://docs.grok.com/grok-bot/chat-and-collaboration  
- https://docs.grok.com/grok-bot/slack
- https://docs.grok.com/grok-bot/routine-triggers
- [官方更新日志](https://grok.com/product/bot/changelog)
- https://x.ai/bot  

### 社区精选

- [Flavio Copes 深潜](https://flaviocopes.com/grok-bot/)  
- [grokguide.si 中文实测教程](https://grokguide.si) — 非官方中文站：Linux/rpm 安装纠错、多 Bot 规则底座、Routine 提案对照；站方自荐
- [DataCamp：Skill / Routine / Approvals](https://www.datacamp.com/tutorial/grok-bot-tutorial)  
- [electrify.tw 中文总览](https://electrify.tw/what-is-grok-bot/)  
- [橙皮书 × Awesome 手册](https://grokbot.aihuangshu.com/)  
- [awesome-grok-bot](https://github.com/RongleCat/awesome-grok-bot)  

资格、Linux/Android、价格等处，社区与文档可能短暂不一致——**以官方与账号内显示为准**。

### 本地截图清单

| 文件 | 仓库路径 |
|------|----------|
| grok-bot-guide-cover-2026.png | docs/assets/grok-bot-guide-cover-2026.png |
| flavio-product-page.jpg | docs/assets/flavio-product-page.jpg |
| flavio-sign-in-screen.jpg | docs/assets/flavio-sign-in-screen.jpg |
| flavio-account-authorization.jpg | docs/assets/flavio-account-authorization.jpg |
| flavio-macos-installer.jpg | docs/assets/flavio-macos-installer.jpg |
| flavio-create-first-bot.jpg | docs/assets/flavio-create-first-bot.jpg |
| flavio-blog-pulse-role.jpg | docs/assets/flavio-blog-pulse-role.jpg |
| flavio-blog-pulse-first-run.jpg | docs/assets/flavio-blog-pulse-first-run.jpg |
| flavio-plugins.jpg | docs/assets/flavio-plugins.jpg |
| flavio-daily-routine.jpg | docs/assets/flavio-daily-routine.jpg |
| flavio-blog-pulse-morning-report.jpg | docs/assets/flavio-blog-pulse-morning-report.jpg |
| 01-overview.png | docs/assets/01-overview.png |
| 02-get-started.png | docs/assets/02-get-started.png |
| 03-computer-and-apps.png | docs/assets/03-computer-and-apps.png |
| 04-bots.png | docs/assets/04-bots.png |
| 05-skills-routines.png | docs/assets/05-skills-routines.png |
| 06-approvals-security.png | docs/assets/06-approvals-security.png |
| 07-use-cases.png | docs/assets/07-use-cases.png |
| 08-troubleshooting.png | docs/assets/08-troubleshooting.png |
| 09-product-page.png | docs/assets/09-product-page.png |
| 10-datacamp-app.png | docs/assets/10-datacamp-app.png |
| 11-datacamp-agent-computer.png | docs/assets/11-datacamp-agent-computer.png |
| 12-datacamp-routine.png | docs/assets/12-datacamp-routine.png |
| 01-grok-build-auth.png | docs/assets/01-grok-build-auth.png |
| 02-handover.png | docs/assets/02-handover.png |
| 03-keys-and-meetup.png | docs/assets/03-keys-and-meetup.png |
| 04-small-site-promo.png | docs/assets/04-small-site-promo.png |

---

*读完就能动手：先建一个窄 Bot，跑通一单草稿，再谈自动化。*

---

## 中文精选文章库（17 篇）

> 本仓库另收录社区长文中文整理/翻译；完整图文指南正文见上文，亦可读 [`docs/guide.md`](./docs/guide.md) 或 [GitHub Pages](https://xianyu110.github.io/grokbot/)。  
> 更新：2026-10-31（Asia/Shanghai）  
> 内容来源：MaynorAI1 Grok Bot **长文书签** + 检索到的长文帖；英文源已**全文译为中文**；配图托管于 [upload.maynor1024.live](https://upload.maynor1024.live)

### 本仓库相关路径

| 路径 | 说明 |
|------|------|
| [`articles/`](./articles/) | **17 篇**分类中文 Markdown（书签长文 + 检索长文） |
| [`docs/guide.md`](./docs/guide.md) / [GitHub Pages](https://xianyu110.github.io/grokbot/) | 《Grok Bot 完整使用指南（2026 图文版）》（与本 README 正文同源） |
| [`meta/`](./meta/) | 文章目录与图床 URL 清单 |

### 分类目录

#### 01-入门上手 · 订阅、安装与第一次对话

- [第 2 天：搭建你的第一个 Grok Bot](./articles/01-入门上手/day2-setup-first-bot.md) — @OutworkVentures（译自英文）
- [让 Grok Bot 先采访你：5 个问题搭好前两个 Bot](./articles/01-入门上手/interview-setup-two-bots.md) — @alpha_founders（译自英文）
- [想用 Grok Bot？先别急着充值：X 订阅套餐与充值渠道说明](./articles/01-入门上手/x-subscription-pricing.md) — @Mulight（中文整理）

#### 02-功能全解 · 功能地图、语音与 A–Z 完整指南

- [Grok Bot 从 A 到 Z：功能、搭建、场景与黑客技巧完整指南](./articles/02-功能全解/grok-bot-a-to-z.md) — @AleiahLock（译自英文）
- [每个 Bot 都能独立设语音：Voice chat 功能实测整理](./articles/02-功能全解/voice-chat-per-bot.md) — @Kedashu（中文整理）

#### 03-工作流与模板 · 官方配置、模板市场与可照抄编排

- [146 个免费 Grok Bot 模板与 20 个值得先开的 GitHub 项目](./articles/03-工作流与模板/146-templates-github.md) — @Greshamtrade（译自英文）
- [10 个值得直接偷走的 Grok Bot 模板](./articles/03-工作流与模板/10-templates-to-steal.md) — @aiedge_（译自英文）
- [读完 18 篇官方指南后：25 个值得照抄的 Grok Bot 配置](./articles/03-工作流与模板/25-setups-from-18-guides.md) — @molodoykiskaeb（译自英文）

#### 04-研究与内容 · 研究分析师、图表信息图与热门用法

- [把 Grok Bot 当成研究分析师：完整实操指南](./articles/04-研究与内容/research-analyst-guide.md) — @Thomas_JonesX（译自英文）
- [用 Grok Bot 做真正会被收藏的图表与信息图（完整流程）](./articles/04-研究与内容/charts-infographics.md) — @x_xJuanchox_xx（译自英文）
- [Grok Bot 本周最火的 5 种用法拆解（可复制指令）](./articles/04-研究与内容/five-hot-use-cases.md) — @WJomes84462（中文整理）

#### 05-接入与联动 · QQ、外链提交、从 Hermes 迁移排岗

- [将 Grok Bot 接入 QQ 的教程（NapCat + OneBot）](./articles/05-接入与联动/qq-napcat-bridge.md) — @lv_chen2006（中文整理）
- [从 Hermes 全量切到 Grok Bot：岗位排岗与个人 Agent 对比](./articles/05-接入与联动/hermes-to-grokbot-roster.md) — @ding_liam（中文整理）
- [外链自动提交 v1.0：Grok Bot 浏览器逐站提交目录站](./articles/05-接入与联动/backlink-auto-submit.md) — @ai_chuhai（中文整理）

#### 06-增长与运营 · 外联获客双 Agent 实操

- [我用来搭建和跑外联获客的那些 Grok Bot](./articles/06-增长与运营/outbound-campaigns-bots.md) — @itzSaasified（译自英文）

#### 07-用法与社区 · 社区真实用法精选

- [180 条回复里挑出的 8 个可直接照做的 Grok Bot 用法](./articles/07-用法与社区/eight-real-usages.md) — @shenpengwdh（中文整理）

#### 08-工具与技巧 · 赠金、模型与周边技巧

- [闲鱼 Gemini AI Pro 赠金：在命令行用上 Gemini 4 Argon](./articles/08-工具与技巧/gemini-argon-cli-credits.md) — @cgnot996（中文整理）

### 收录说明

#### 已收录（长文书签 6 + 检索长文）

书签长文：`ai_chuhai` 外链提交、`Greshamtrade` 146 模板、`shenpengwdh` 8 用法、`cgnot996` Gemini Argon、`Mulight` X 套餐、`ding_liam` Hermes→排岗。

检索长文：AleiahLock A–Z、molodoykiskaeb 25 配置、itzSaasified 外联、Thomas_JonesX 研究、Juanchox 图表、aiedge_ 10 模板、OutworkVentures Day2、alpha_founders 采访式入门、lv_chen2006 QQ、WJomes84462 五用法、Kedashu 语音等。

#### 刻意跳过

- **短书签**（未达约 800–1000 字 / 无 note_tweet 长文）：如 WildVariable01、jinchenma、miles_mazy、Lonely FreeToken（短）、aehyok（非长文）、LiuweijiaVip、xoyif、0xlangeai、QianXigua、Timojoy、ai_chuhai 挖词短帖等。
- **推广/联盟向短帖**：`Sukiea1008` GamsGO 万圣节优惠帖（非 Grok Bot 长文教程）。
- Aleiah 引用链：用完整 X Article「Grok Bot A–Z」替代短引用帖。

### 图床

文章内图片已上传至 `https://upload.maynor1024.live/file/...`。映射见 [`meta/cdn_urls.json`](./meta/cdn_urls.json)。

### 文章库贡献与免责

- 欢迎 Issue / PR 补充长文来源；请附原帖链接与作者。
- 正文为学习整理与翻译，**不代表** xAI / X / 原作者立场；价格、额度、地区可用性以官方与 App 内为准。
- 涉及账号、支付、隐私删除、外联发送等操作：自行承担风险，保留人工审批。
- 原作者与源链接均保留在各篇文首。

## 资源索引自动同步

[Grok Bot 教程与资源索引](docs/awesome-index.md)每天 09:30（日本时间 JST，北京时间 08:30）自动同步。工作流会抓取官方文档和 GitHub 仓库信息、去重并检查链接，有变更时自动提交到 main 并更新在线网站。

手动运行：打开 [Daily resource sync](https://github.com/xianyu110/grokbot/actions/workflows/daily-sync.yml)，选择 **Run workflow**，分支选择 main。

本地运行（仅需 Python 3.10+ 标准库）：

```bash
python3 -m unittest discover -s tests
python3 scripts/sync_resources.py
```

需要新增或调整精选资源时，编辑 data/sources.json。
