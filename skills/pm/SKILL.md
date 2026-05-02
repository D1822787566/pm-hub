---
name: pm
description: Use when user types `/pm` to manage project requirements (PM.md). Single entry for all PM operations — adding requirements, changing direction, capturing references, or initializing PM.md. PM.md is the project blueprint: it defines what the project is (L1 positioning), who it serves (L2 user stories), and what each requirement needs (L3 REQ entries). Feature-dev consumes it; dealEx writes back to it.
---

# PM — 项目管理（需求蓝图）

## 术语定义

| 术语 | 归属 | 含义 |
|---|---|---|
| **需求（REQ-XXX）** | PM.md | 产品要什么能力，粗颗粒，全程追踪（💡→✅）。由 PM skill 管理 |
| **功能（feature）** | feature-dev | 一次交付的具体实施，对应 `features/<date>-<name>/` 文件夹，带 spec + AC |

**数据关系**：一条需求由多个功能兑现（常规）；一个功能可归属多条需求（罕见，默认 1 条）。多对多。

⚠️ **本 skill 后续出现的「需求」均指 PM 的需求（REQ），不是 feature-dev spec 里写的功能规格。feature-dev 那边对应的是「功能」。**

## PM.md 三层结构

| 层 | 内容 | 稳定性 | 回答 |
|---|---|---|---|
| **L1 项目定位** | 这是啥 / 为谁 / North Star / 不做什么 | 季度级 | 这个项目在干嘛 |
| **L2 用户故事** | "作为 <用户>，我想…以便…"，每条挂一组模块 | 中，新模块才加 | 为谁解决什么价值 |
| **L3 需求** | REQ-XXX + 描述 + 进度时间线 + 关联（功能 / 异常 / 参考资料） | 最活 | 每条需求做到哪了 |

## 一个需求（REQ）条目的格式

```markdown
### REQ-002: 每日聚焦视图

**归属**: US-2 每日聚焦
**描述**: 默认视图只显示今天到期的 + 标记为今天的任务，最多 5 条，按优先级排序。
**进度**: 💡->🎨->🛠️P1✅ P2🔄
**当前**: P2 优先级排序开发中（P1 已完成 today 视图基础）

**关联**:
- 功能:
  - `features/20260110-today-view/`（P1 today 视图基础）✅
- 异常:
  - `exception_deal/20260112_today_view_empty_when_no_due.md`（无到期任务时视图空白）🔄
- 参考资料:
  - （无）
```

### 字段说明

| 字段 | 谁填 | 谁更新 |
|---|---|---|
| **归属** | PM skill（初始化或新增时） | —（不动，除非合并/拆分 US） |
| **描述** | PM skill（grill me 对话产出） | `/pm review` 变更审查时更新 |
| **进度** | PM skill 设初始值 | feature-dev Phase 5 回写 / dealEx 修复后回写 / 直编 |
| **当前** | PM skill 设初始值 | feature-dev Phase 5 / dealEx 修复后 / 随时直编 |
| **功能** | — | feature-dev Phase 5 自动追加 |
| **异常** | — | dealEx 创建/修复时追加 |
| **参考资料** | PM skill 捕获 | 随时直编或 `/pm` 追加 |

**进度 emoji**：💡想法 → 🎨设计 → 🛠️实施（可分 Part：P1✅ P2🔄）→ 🚀交付 → 📊验证 → ✅完成 → ⏸️暂停 / ❌放弃

## Trigger

- **`/pm`** — 所有 PM 操作的单入口，自然语言描述意图

```
/pm 初始化
/pm 我想给移动端加离线缓存能力
/pm 把这篇链接挂到「每日聚焦」需求上
/pm 「每周回顾」的方向我想改一下
/pm 周回顾需求的进度更新一下
```

**不要要求用户提供 REQ-XXX 编号**。从自然语言中解析意图，搜 PM.md 匹配。拿不准意图时列 2-3 种可能让用户选，不要猜。

## 意图路由

读取用户输入后，按信号词路由：

| 信号词 | 意图 | 执行 |
|---|---|---|
| 初始化 / init / 建 PM | 首次建 PM.md | → [场景 A/B] 初始化（见下方） |
| 想做 / 加 / 新增 / 新功能（描述的是新东西） | 蓝图中加新需求 | → [流程 1] 新增需求 |
| 挂 / 加链接 / 参考 / 资料 / 文档 / 网址（指向已有 REQ） | 追加参考资料 | → [流程 2] 追加资料 |
| 改 / 调整 / 方向 / 范围 / 拆 / 合并 / 进度更新（指向已有 REQ） | 修改需求 | → [流程 3] 修改需求 |

**路由边界规则**：
- "一句话里同时有加资料和改方向" → 先确认用户意图再执行
- "描述了一个新东西但跟已有 REQ 描述很像" → 列出候选 REQ，问用户是新建还是归入已有
- "PM.md 不存在且不是初始化意图" → 提示先 `/pm 初始化`
- 都判不出来 → 列出 2-3 种可能让用户选

## 场景 A：新项目初始化（greenfield）

用户有新项目想法，PM skill 引导对话建 PM.md。

```
引导式对话（grill me，不是问卷）：
  ① 项目是什么？（一句话定位）
  ② 为谁解决什么？（拆成用户故事，每条格式"作为…我想…以便…"）
  ③ 每个故事下有哪些需求？（粗颗粒，what not how）
  ④ North Star 是什么？不做什么？
  → 写入 PM.md（三层全铺） → 展示确认
```

关键：对话是 grill me 审问式——"你说的这个到底是 US-2 的延伸还是新方向？""不做这个有什么代价？"——不是问卷填空。

## 场景 B：现有项目初始化（brownfield）

现有项目（已有 features/ 和 exception_deal/ 但还没 PM.md）走场景 B。扫项目实况 → 归纳 → 建完整 PM.md。

```
① 读项目资产：
   - CLAUDE.md / README.md（项目概述 + 模块结构）
   - features/INDEX.md（已有功能记录）
   - exception_deal/README.md（已有异常记录）
② 写 L1 定位：从 CLAUDE.md 项目概述提取
③ 写 L2 用户故事：模块结构 -> 归并成 US
④ 划分 L3 需求：按产品意图把已有功能归到 REQ 下
   - 不与功能一对一（功能是实施实例，REQ 是产品需求）
   - 多个功能常归一条 REQ（如多个 CLI 相关功能 -> "快速捕获""别名缩写""补全"几条 REQ）
   - 横切工作建独立 REQ（如"移动端体验"）
⑤ 挂已有链接：每个 REQ 下列出关联的功能文件夹 + 异常文件
⑥ 写入 PM.md → 展示确认
```

此场景的产出是一份**完整的** PM.md（不是 2-3 个示例），以后每次 /feature 都从这份蓝图自动认领。

## 核心铁律

- **只管 what/why**——碰 how 是 feature-dev 的活
- **对话引导，不问卷**——跟废弃的 prd-write 区别开：prd-write 是填空，PM 是讨论
- **PM.md 是 source of truth**——feature-dev 和 dealEx 的链接回写都指回它
- **拿不准就问，不猜**——列出候选让用户选，比做错了再改便宜
- **PM.md 不存在时，除初始化外所有操作先提示建 PM.md**
- **feature-dev Phase 0 定位 REQ 时，搜 PM.md；Phase 5 回写**

---

## 流程 1：新增需求

用户描述一个想做的新东西（不在已有 REQ 中）。

```
grill me 对话（3-5 轮，审问式收敛）：
  ① 这解决什么问题？（why）
  ② 现在没有它，你怎么凑合的？（pain point 验证）
  ③ 它是现有某条 US 的自然延伸，还是全新方向？
     → 归属到现有 US，或新建 US
  ④ 你脑子里有没有参考——某个产品、某篇文章、某篇文档？
     → URL 捕获；怕失效的内容抓成 docs/references/REQ-XXX-<topic>.md
  ⑤ 不做它有什么代价？（优先级锚点）
  → 产出：一句话描述 + 归属 US + 参考资料 + 初始进度 💡想法
  → 写入 PM.md（在对应 US 下追加 REQ 条目） → 确认
```

**配发 REQ-XXX**：按已有最大编号 +1。第一个需求从 REQ-001 开始。

**参考资料存放约定**：
- 本地文档进 `docs/references/`，命名 `REQ-XXX-<topic>.md`
- URL 直接在 PM.md 链接，不强制归档
- 抓取内容到本地时标注来源 URL 和抓取日期

## 流程 2：追加资料

用户想把一篇文章/链接/文档挂到某个已有需求上。

```
① 搜 PM.md 匹配目标 REQ（不确定时列出候选让用户选）
② 接收资料（URL / 本地路径）
③ 问：要不要抓下来归档？（URL → docs/references/）
④ 在目标 REQ 的「参考资料」列表追加一行
⑤ 展示更新后的条目 → 确认
```

## 流程 3：修改需求

用户想改需求的方向/范围/描述，或拆合 REQ，或更新进度。

### 3.1 改描述/方向/范围（触发变更审查）

```
① 搜 PM.md 匹配目标 REQ
② 拉出全部关联（功能 + 异常 + 参考）
③ 问清楚要改什么
④ 影响分析：
   - 已完成的功能里哪些跟旧范围有关，改了会不会变废
   - 关联的异常哪些可能因方向变更而复现或变得无关
   - 拆合的话，功能怎么重归属
⑤ 报告 + 推荐 → 用户确认 → 更新 PM.md
```

### 3.2 拆合 REQ

- **拆分**：原 REQ 范围太宽 → 拆成 REQ-A / REQ-B，功能各归其主，原 REQ 归档（标注"已拆分"）
- **合并**：两条 REQ 实际是同一件事 → 合并为一条，功能列表汇总，被合并的归档（标注"已合并到 REQ-XXX"）

### 3.3 更新进度

用户说"XX 需求进度更新一下"——搜 PM.md 匹配 → 问新进度 → 更新「进度」emoji 链 +「当前」描述 → 确认。不触发变更审查。

---

## 直编边界

以下操作**不走 skill，直接编辑 PM.md**：
- 改错字 / 润色描述（不改方向）
- 更新「当前」字段（手动补一句现状）
- 手动补参考资料的路径（已知要加什么）
- 修格式

---

## PM.md 不存在时的行为

| 用户意图 | 行为 |
|---|---|
| 初始化 | 执行场景 A 或 B |
| 其他所有操作 | 提示"PM.md 还不存在，要先初始化吗？"→ 用户确认后走场景 B |

## 更新 PM.md 的结构化规则

**❌ 不要**批量改写整个文件。PM.md 长大后会到几百行，批量重写容易丢数据。

**✅ 用 Edit 精确修改**：
- 新增 REQ → 在对应 US 区域末尾插入
- 追加功能链接 → 在 REQ 条目的「功能」列表末尾插一行
- 追加异常链接 → 在 REQ 条目的「异常」列表末尾插一行
- 追加参考资料 → 在 REQ 条目的「参考资料」列表末尾插一行
- 更新进度 → 替换「进度」和「当前」两行的值
- 修改 US 区域或 L1 定位 → 由用户确认后精确替换对应段落

---

## 与 feature-dev 的交互

### Phase 0（feature-dev 侧）

feature-dev 启动后、复杂度分级之前：
- 读 PM.md
- 本次功能归属哪条 REQ？（从自然语言或显式 ID 匹配）
- 找不到 → 问用户：这是新需求吗？→ 是 → 提示先 `/pm` 加需求；否 → 用户指出归属
- PM.md 不存在 → 跳过（向后兼容，不阻塞 feature-dev）

### Phase 5（feature-dev 侧）

feature-dev 合并前：
- 把功能文件夹路径 + Part 标注 + 当前状态写进对应 REQ 的「功能」列表
- 更新 REQ 的「进度」emoji 链和「当前」描述
- 用 Edit 精确修改，不重写 PM.md

## 与 dealEx 的交互

dealEx 创建异常文档和修复后，回写 PM.md 对应 REQ 的「异常」列表。详见 dealEx SKILL.md。

## Kanban 看板

PM skill 的所有写入操作（新增需求、修改需求、追加资料/功能/异常链接）在执行完毕后，**自动**刷新看板。

生成器提供两个等价版本（Node.js / Python），自动检测环境中哪个可用：

```bash
# 优先 Python（macOS/Linux 预装，零门槛）
python3 .claude/skills/pm/generate-kanban.py

# fallback Node.js
node .claude/skills/pm/generate-kanban.js
```

这会在项目根产出 `kanban.html`——一个自包含的三 Tab 可视化页面，浏览器打开即用。

### 三个 Tab

| Tab | 内容 | 适用场景 |
|---|---|---|
| **看板** | US 横向分列，REQ 卡片堆叠，全部展开 Features / Exceptions / References | 查看每条需求的具体内容 |
| **进度全景** | 所有 REQ 管道式进度条，按 US 分组，颜色编码（绿=完成/黄=进行中/灰=未开始） | 快速扫整体推进情况 |
| **时间线** | GitHub 风格日历热力图（近 6 个月），颜色深浅 = 当日交付数量，hover 显示详情 | 查看开发节奏和交付密度 |

### 生成器特性
- **零依赖**：纯 Node.js 标准库（`fs` + `path`），不装任何 npm 包
- **跨项目可移植**：把 `.claude/skills/pm/generate-kanban.js` 复制到任意有 PM.md 的项目，`node generate-kanban.js` 即产出同款三 Tab 看板。解析器只认 PM.md 的三层结构（L1/L2 US/L3 REQ），不依赖任何特定项目的代码
- **文件位置**：脚本在 `.claude/skills/pm/generate-kanban.js`（不占根目录），产出 `kanban.html` 在项目根（.gitignore 已加）
- **自动刷新时机**：PM skill 每次写 PM.md → feature-dev Phase 5 回写 → dealEx 回写，三个入口都会自动跑这条命令
