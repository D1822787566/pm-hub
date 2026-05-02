---
name: feature-dev
description: Use when user types `/feature` to develop a new feature or add functionality. Orchestrates brainstorming → spec → review → implementation → QA → merge with mandatory multi-agent workflow. Every phase and subagent MUST execute; none may be skipped.
---

# Feature Development — Multi-Agent Workflow

## 术语定义

| 术语 | 归属 | 含义 |
|---|---|---|
| **需求（REQ-XXX）** | PM.md | 产品要什么能力，粗颗粒，全程追踪（💡→✅）。由 PM skill 管理 |
| **功能（feature）** | feature-dev | 一次交付的具体实施，对应 `features/<date>-<name>/` 文件夹，带 spec + AC |

- 一个需求由多个功能兑现（常规）；一个功能可归属多条需求（默认 1 条，真·跨需求才多条）
- feature-dev Phase 0 定位本次功能归属哪条需求；Phase 5 回写 PM.md
- 本 skill 内后续出现的「需求规格」「需求评审」均指**功能的规格和评审**，不要与 PM 的「需求」混淆
- PM.md 不存在时 Phase 0 的 REQ 定位步骤跳过（向后兼容）

## Trigger

- **`/feature`** — 用户想要开发新功能或添加功能 → 启动完整开发流程

## 核心铁律

- **主 Agent 是调度器，不是执行者。** 主 Agent 只负责：协调流程、启动子 Agent、等待结果、向用户展示方案、最终 commit。
- **每个阶段必须执行，不可跳过、不可合并、不可省略。** 即使功能看起来"很简单"，也必须完整走完所有阶段。
- **串行阶段必须等待完成。** 前一个子 Agent 完成前，不得启动下一个（同一 dispatch 内的阶段除外）。
- **并行阶段仅限无依赖任务。** 只有当多个任务之间没有依赖关系时才可并行 dispatch。
- **文档驱动协作。** 子 Agent 之间通过文档传递信息，每个 Agent 只写自己负责的部分。
- **失败留待用户决策。** 任何阶段卡住时，向用户展示情况，等待用户指示。

## 复杂度分级（Phase 0 首步执行）

> **Phase 0 的第一个动作**是对用户需求做复杂度分级。分级决定每个 Phase 的执行深度和 dispatch 策略，但所有 Phase 仍然全部执行。

| 级别 | 判断标准 | 典型示例 |
|---|---|---|
| **T1** | 单文件改动 / <50 行 / 无架构变更 / 无跨模块影响 | 修个 bug、改文案、加个按钮、改样式 |
| **T2** | 2-5 文件 / 单模块内 / 有 API 变更 | 加列表页、加配置面板、加表单 |
| **T3** | 跨模块 / 架构变更 / >5 文件 / 新数据模型 | 新系统、新模块、重构、性能优化 |

**分级规则：**
- 不确定时向上靠（宁可做 T2 不做 T1）
- 用户明确说"很简单"或"小改动"→ T1
- 涉及新数据表、新模块注册、跨模块 API → 至少 T3
- 前端视觉优化类需求 → 至少 T2（因 Phase 0.5）

### 分级 dispatch 总览

| 阶段 | T1（小任务） | T2（中等） | T3（复杂） |
|---|---|---|---|
| **Phase 0** Brainstorming | 主 Agent 快速分析 + 用户确认方向 | 简化 brainstorming（可跳 9 步中的低价值步骤） | 完整 brainstorming skill |
| **Phase 0.5** Visual Design | 跳过（非视觉需求） | design skills **并行** | design skills **串行**（深度方案） |
| **Phase 1+2** Spec + Review | **合并为 1 个 dispatch**（spec writer 兼任自审） | **合并为 1 个 dispatch**（spec writer 兼任自审） | 分开：Phase 1 → Phase 2 |
| **Phase 3** Implementation | 跳过 writing-plans，直接按 spec 实现 | 简化 plan（文件级） + subagent-driven-dev | writing-plans + subagent-driven-dev |
| **Phase 4** QA | 精简 QA（自动化检查 + 代码审查摘要） | 标准 QA | 完整 QA |
| **Phase 5** Merge | 相同 | 相同 | 相同 |
| **总 dispatch 数** | **~3** | **~5** | **~7+** |

## 前端视觉优化铁律

当用户需求涉及**前端页面效果优化、UI 视觉改进、页面样式美化、组件视觉改版**时（关键词：优化页面效果、改一下样式、视觉不好看、排版太乱了、颜色不协调、做个好看的、美化、视觉升级），**必须**在 Phase 0 之后、Phase 1 之前，执行 **Phase 0.5: Visual Design**。

- **T1 视觉任务**：design skills 并行 -> 整合
- **T2 视觉任务**：design skills 并行 -> 整合
- **T3 视觉任务**：design skills 串行 -> 整合（串行可获得更深度的方案迭代）

> **铁律**: 前端视觉优化任务中，Phase 0.5 不可跳过、不可主 Agent 自己决定视觉方案。design skills 列表来自 `.pm-hub/config.yaml`（见下方「design_skills 配置」）。

## 整体流程

```dot
digraph feature_dev {
    rankdir=TB;

    "Phase 0: 复杂度分级\n+ Brainstorming" [shape=box fillcolor=lightyellow style=filled];
    "Phase 0.5: Visual Design\n(仅视觉优化任务)" [shape=box fillcolor=lightgoldenrod style=filled];
    "Phase 1+2: Spec + Review" [shape=box fillcolor=lightblue style=filled];
    "Phase 3: Implementation" [shape=box fillcolor=lightgreen style=filled];
    "Phase 4: QA Verification" [shape=box fillcolor=lightcoral style=filled];
    "Phase 5: Merge & Commit" [shape=box fillcolor=lightyellow style=filled];

    "Phase 0: 复杂度分级\n+ Brainstorming" -> "是否视觉优化?" [shape=diamond];
    "是否视觉优化?" -> "Phase 0.5: Visual Design\n(仅视觉优化任务)" [label="是"];
    "是否视觉优化?" -> "Phase 1+2: Spec + Review" [label="否"];
    "Phase 0.5: Visual Design\n(仅视觉优化任务)" -> "Phase 1+2: Spec + Review";
    "Phase 1+2: Spec + Review" -> "评审通过?" [shape=diamond];
    "评审通过?" -> "Phase 3: Implementation" [label="是"];
    "评审通过?" -> "Phase 1+2: Spec + Review" [label="否，修改后重审"];
    "Phase 3: Implementation" -> "Phase 4: QA Verification";
    "Phase 4: QA Verification" -> "验证通过?" [shape=diamond];
    "验证通过?" -> "Phase 5: Merge & Commit" [label="是"];
    "验证通过?" -> "向用户展示失败信息\n等待决策" [shape=box fillcolor=lightcoral style=filled label="否"];
}
```

## 各阶段详细说明

### Phase 0: 定位 PM 需求 + 复杂度分级 + Brainstorming

**Step 0 — 定位 PM 需求（PM.md 存在时必做，不存在则跳过）：**
1. 读项目根目录 `PM.md`（不存在则跳过此步，标注"PM.md 不存在，跳过 REQ 定位"）
2. 从用户自然语言中提取关键词，搜索 PM.md 匹配 REQ 条目
3. 匹配到 1 条 → 确认"本次功能归属 REQ-XXX: <需求名>"，展示给用户
4. 匹配到多条 → 列出候选 REQ 让用户选
5. 匹配不到 → 问用户："这是新需求吗？" → 是 → 提示用户先 `/pm` 加需求，可暂停 feature-dev 等待 PM.md 更新；否 → 用户指出归属
6. 确定 REQ 后在本次功能的 spec 头部记录：`归属需求: REQ-XXX`

> 一个功能可归属多条需求（默认 1 条，真·跨需求才多条）。归属信息用于 Phase 5 回写 PM.md。

**Step 1 — 复杂度分级（所有任务必做）：**
- 根据上方分级表判断 T1/T2/T3
- 向用户展示分级结果和理由，等待确认
- 分级结果决定后续所有 Phase 的执行策略

**Step 2 — Brainstorming：**

| 级别 | Brainstorming 策略 |
|---|---|
| T1 | 主 Agent 快速分析需求，提出设计方案，用户确认即可。不走完整 brainstorming skill |
| T2 | 调用 brainstorming skill，但可跳过 9 步中的低价值步骤（如竞品分析、多方案对比） |
| T3 | 完整调用 brainstorming skill，严格遵循 9 步流程 |

- **产出**: `features/YYYYMMDD-<feature-name>/design.md`（T1 可简化为几行设计决策记录）

> **铁律**: 在 brainstorming 完成并获得用户批准前，不得进入下一阶段。

### Phase 0.5: Visual Design（仅视觉优化任务）

- **触发条件**: 用户需求涉及前端页面效果优化
- **T1/T2 非视觉任务**: 直接跳过此阶段
- **design skills 来源**: 读项目根 `.pm-hub/config.yaml` 的 `design_skills` 列表（不存在则用默认 `[huashu-design]`）
- **T3 视觉任务**: design skills **串行**（深度迭代）
- **T1/T2 视觉任务**: design skills **并行** -> 整合

**design_skills 配置：**

| config 状态 | 行为 |
|---|---|
| `.pm-hub/config.yaml` 不存在 | 默认 `[huashu-design]`（需先 `npx skills add alchaincyf/huashu-design`） |
| `design_skills: []`（空） | 跳过 Phase 0.5 |
| 1 个 skill | 单调 |
| 2+ 个 skill | T1/T2 并行，T3 串行 |

**并行执行方式（T1/T2 视觉，2+ skills）：**
1. 同时 dispatch `design_skills` 列表中的**所有** skill，都接收 brainstorming 产出作为输入
2. 等待全部完成
3. 主 Agent 整合多份产出为 `visual-spec.md`

**串行执行方式（T3 视觉，2+ skills）：**
1. 先 dispatch 列表中第一个 skill，产出设计方向
2. 再 dispatch 下一个 skill，传入前序产出，进行高保真探索
3. 依此类推；主 Agent 整合最终产出为 `visual-spec.md`

**单调执行方式（1 个 skill）：**
1. dispatch 该 skill，接收 brainstorming 产出
2. 主 Agent 整合产出为 `visual-spec.md`

- **产出**: `features/YYYYMMDD-<feature-name>/visual-spec.md`

### Phase 1+2: Spec Writing + Requirement Review

#### T1/T2 — 合并 dispatch（1 个 Spec Writer 子 Agent）

Dispatch 一个 Spec Writer 子 Agent，同时完成 Phase 1 和 Phase 2：

1. **Phase 1 — 写 spec**: 根据 `spec-template.md` 填写完整需求规格
2. **Phase 2 — 自审清单**: 写完后立即执行以下检查：
   - spec-template 所有章节是否已填写？
   - 用户故事与验收标准是否对应？
   - 架构设计与接口变更是否匹配？
   - 技术方案是否可行？
   - 文件变更清单是否完整？
3. **输出**:
   - `features/YYYYMMDD-<feature-name>/spec.md`（完整 spec）
   - `features/YYYYMMDD-<feature-name>/review.md`（自审结果：✅ 通过 + 检查摘要）
4. 如果自审发现严重问题 → 自行修复后重新检查

> **铁律**: Phase 1 和 Phase 2 都在此 dispatch 中执行，不可省略任何一个。自审清单是 Phase 2 的精简形式，不是跳过。

#### T3 — 分开 dispatch（2 个子 Agent）

- **Phase 1**: 主 Agent 写 spec（同现有流程）
- **Phase 2**: 独立 Requirement Reviewer 子 Agent（使用 `./requirement-reviewer-prompt.md`）
- 评审不通过 → 主 Agent 修改 spec → 重新 dispatch reviewer

### Phase 3: Implementation

#### T1 — 直接实现（跳过 writing-plans）

| 步骤 | 执行者 | 说明 |
|---|---|---|
| 1. 确定实现范围 | 主 Agent | 从 spec 提取需要改的文件和改动点 |
| 2. 实现代码 | 实现子 Agent（1 个） | 按 spec 直接写代码 |
| 3. Spec review | 审查子 Agent | 检查实现是否符合 spec |

> T1 任务改动量小，不需要写 plan 文档。直接从 spec 到代码。

#### T2 — 简化 plan + 实现

| 步骤 | 执行者 | 说明 |
|---|---|---|
| 1. 写 plan | 主 Agent | 文件级实现计划（不需要 task-level 细分） |
| 2. 实现代码 | 实现子 Agent(s) | 按 plan 执行，可并行无依赖任务 |
| 3. Review | 审查子 Agent | spec compliance + code quality |

#### T3 — 完整流程

| 步骤 | 执行者 | 说明 |
|---|---|---|
| 1. 写 plan | `superpowers:writing-plans` | 完整 task-level 实现计划 |
| 2. 实现代码 | `superpowers:subagent-driven-development` | 按依赖分析并行/串行 dispatch |
| 3. Review | 审查子 Agent | 每个任务: implementer → spec review → code quality review |

### Phase 4: QA Verification

#### T1 — 精简 QA

Dispatch 1 个精简 QA 子 Agent：
- 运行自动化检查（类型检查、测试、构建）
- 对照 spec 验收标准逐项检查代码实现
- 输出精简 `qa.md`（通过/未通过 + 问题列表）

#### T2 — 标准 QA

Dispatch 1 个 QA 子 Agent（使用 `./qa-reviewer-prompt.md`），完整验证流程。

#### T3 — 完整 QA

Dispatch 1 个 QA 子 Agent，完整验证 + 副作用检查 + 代码规范审查。

#### 验证结果处理

| 结果 | 处理 |
|---|---|
| ✅ 全部通过 | 进入 Phase 5 |
| ❌ 部分失败 | 向用户展示失败信息，等待用户决策 |

### Phase 5: Merge & Commit（所有级别相同）

- **执行者**: 主 Agent
- **操作**:
  1. 更新 `features/INDEX.md` 功能面板，添加功能记录
  2. 更新 `features/YYYYMMDD-<feature-name>/status.md` 状态为"已完成"
  3. **回写 PM.md**（PM.md 存在且 Phase 0 确定了归属需求时）：
     - 在对应 REQ 条目的「功能」列表末尾追加一行：`- features/YYYYMMDD-<name>/`（Part 标注 + 简述）🛠️→🚀`
     - 更新 REQ 条目的「进度」emoji 链（如 🛠️P1✅）和「当前」描述
     - 用 Edit 精确修改，不重写 PM.md
     - PM.md 不存在则跳过
     - 回写后执行 `node .claude/skills/pm/generate-kanban.js` 刷新看板
  4. 调用 `superpowers:finishing-a-development-branch` 完成分支流程
  5. **提交代码**（squash merge 到 main）：
     - `git checkout main`
     - `git merge --squash feature/YYYYMMDD-<feature-name>`
     - `git commit` — 按下方 Git 提交信息规范
     - `git branch -d feature/YYYYMMDD-<feature-name>` — 删除已合并的 feature 分支
  6. **push 到远程**（仅当 `.pm-hub/config.yaml` 的 `auto_push` 为 true）：
     - `git push origin main`
     - push 失败时向用户报告错误，等待指示（不自动重试）

## 功能面板（features/INDEX.md）

`features/INDEX.md` 是功能开发的主面板，记录所有已开发功能的状态：

```markdown
# 功能开发面板

| 日期 | 功能名称 | 状态 | Spec 路径 | 简述 |
|---|---|---|---|---|
- Feature: features/20260103-cli-quick-add-aliases/
| 2026-05-10 | 消息撤回 | 🚧 开发中 | `features/20260510-message-recall/spec.md` | 允许用户在 2 分钟内撤回消息 |
```

### 状态枚举

| 状态 | 含义 |
|---|---|
| 📝 规划中 | Phase 0-1 完成 |
| ✅ 评审通过 | Phase 2 通过 |
| 🚧 开发中 | Phase 3 进行中 |
| 🔍 验证中 | Phase 4 进行中 |
| ✅ 已完成 | Phase 5 完成 |
| ⏸️ 已暂停 | 用户决定暂停 |

## 文件结构

```
features/
  INDEX.md                                    # 功能开发面板
  YYYYMMDD-<feature-name>/
    design.md                                 # 设计文档（Phase 0，brainstorming 产出）
    visual-spec.md                            # 视觉方案摘要（Phase 0.5，仅视觉任务）
    spec.md                                   # 需求规格（Phase 1）
    review.md                                 # 需求评审（Phase 2）
    plan.md                                   # 实现计划（Phase 3，T2/T3）
    qa.md                                     # QA 验证（Phase 4）
    status.md                                 # 阶段状态跟踪
```

## 主 Agent 常见违规（禁止行为）

| 违规行为 | 正确做法 |
|---|---|
| 跳过复杂度分级直接开始 | Phase 0 首步必须分级 |
| 跳过 brainstorming 直接写 spec | 先执行 Phase 0 |
| 前端视觉优化任务中跳过 Phase 0.5 | 必须调用 design skills |
| 主 Agent 自行决定前端视觉方案 | 交由 Phase 0.5 的 design skills 产出 |
| 跳过 requirement review 直接实现 | 先执行 Phase 2（即使合并到 Phase 1 dispatch 中） |
| 跳过 QA verification 直接提交 | 先执行 Phase 4 |
| 主 Agent 自己写实现代码 | 启动实现子 Agent |
| 主 Agent 自己做 QA 验证 | 启动 QA 子 Agent |
| T3 任务合并 Phase 1+2 | T3 必须分开 dispatch |
| T3 视觉任务并行调用 design skills | T3 视觉必须串行（列表内 design skills 依序执行） |
| 并行启动有依赖关系的任务 | 确认无依赖后才可并行 |
| 省略 spec-template 中的章节 | 每章必填，不适用也要注明 |

## 异常处理

任何阶段遇到无法继续的情况：

1. 主 Agent 向用户展示当前状态、卡住原因、可能的选项
2. **等待用户决策**，不要自行选择路径
3. 用户确认后，按用户指示继续

## Git 提交信息

功能开发完成后提交代码，提交信息语言由 `.pm-hub/config.yaml` 的 `commit_language` 决定（默认 `en`，可选 `zh`），格式为 conventional commits + 结构化 body：

```
<type>(<scope>): <功能简述>

## 改动摘要
<一句话说明做了什么>

## 改动文件
- path/to/file1.ts — 改动说明
- path/to/file2.vue — 改动说明

## 关联
- Feature: features/YYYYMMDD-<feature-name>/
- PM: REQ-XXX（如有关联）
```

**字段说明：**
- `type` 取值：`feat`（新功能）/ `fix`（修复）/ `refactor`（重构）/ `style`（样式调整）/ `docs`（文档）
- `scope` 填模块名，如 `cli`、`web`、`mobile`
- 功能简述、改动摘要、改动说明跟随 `commit_language` 设置

**示例：**
```
feat(cli): 支持任务别名缩写快速添加

## 改动摘要
新增 `tt a` / `tt d` 等别名缩写，缩短常用命令的输入长度。

## 改动文件
- cli/commands/add.ts - 新增 add 命令别名 a
- cli/commands/done.ts - 新增 done 命令别名 d
- cli/aliases.ts - 别名映射表

## 关联
- Feature: features/20260103-cli-quick-add-aliases/
```
