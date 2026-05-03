# pm-hub

> PM-as-hub 编排层 for Claude Code：需求生命周期 + 复杂度分级的功能交付 + 异常流程 -- 一个闭环。

[English](README.md) | [中文](README.zh.md)

[方法论白皮书](docs/methodology.md) · [PM.md 示例](examples/PM.md) · [实战案例](docs/case-study.md)

## 为什么做

大多数 Claude Code skill 集合是**工具箱**--`brainstorming`、`writing-plans`、`subagent-driven-development` 单独用都很好，但没有什么把它们编排成一个状态机，带：

- **复杂度分级缩放**--1 行 typo 修复和跨模块重构不该跑同一个 7 阶段流水线。
- **单一事实源**--把每个功能和每个 bug 修复都回连到一个产品需求，双向回写。

pm-hub 就是填补这两个空缺的**编排层**。三个 skill，一份蓝图：

| Skill | 触发 | 职责 |
|---|---|---|
| **pm** | `/pm` | 维护 `PM.md`--3 层蓝图（定位 / 用户故事 / 需求）。Hub 本体。 |
| **feature-dev** | `/feature` | 多 Agent 流水线：brainstorm -> spec -> review -> implement -> QA -> merge。dispatch 深度按复杂度缩放：T1 ~3，T2 ~5，T3 ~7+。 |
| **dealEx** | `/dealEx` | 异常流程，**动态**复杂度判定（L1/L2/L3 在根因分析*之后*决定）+ 升级机制保留前序成果。 |

每个功能、每个 bug 修复都回写 `PM.md`。蓝图始终活着。

完整方法论见 [methodology](docs/methodology.md)。

## 差异点

| 维度 | spec-kit | superpowers | pm-hub |
|---|---|---|---|
| Spec 驱动开发 | ✅ | 部分 | ✅ |
| 复杂度分级（按规模裁剪流程） | ❌ | ❌ | ✅ T1/T2/T3 + L1/L2/L3 |
| 需求 ↔ 功能 ↔ 异常闭环 | ❌ | ❌ | ✅ |
| 动态复杂度（根因后判定） | ❌ | ❌ | ✅ |
| 异常流程作为一等公民 | ❌ | ❌ | ✅ |
| 自托管看板 + 时间线热力图 | ❌ | ❌ | ✅ 零依赖 |

## 实战验证

pm-hub 跑在一个单人开发者的工作台上，4 个月内交付 **100+ 功能、解决 30+ 异常**。每个 feature 文件夹带 spec + 验收标准 + QA 报告；每个异常带根因 + 修复 + 验证。不是 demo 项目。

完整数据和样例见 [docs/case-study.md](docs/case-study.md)。*（case study 待写）*

## 快速开始

```bash
# 1. 复制 skills 到你的项目
cp -r skills/* .claude/skills/

# 2. 安装前置依赖：superpowers（feature-dev 编排它的 5 个 skill）
#    https://github.com/obra/superpowers

# 3. （可选）安装 huashu-design 用于视觉 Phase 0.5
npx skills add alchaincyf/huashu-design

# 4. 初始化 PM.md（greenfield 或 brownfield）
/pm init

# 5. 开发一个功能
/feature 我想给 dashboard 加暗色模式

# 6. 处理一个异常
/dealEx dashboard 的 /api/weather 报 500
```

完整的蓝图样例见 [examples/PM.md](examples/PM.md)。

## 依赖

- **[superpowers](https://github.com/obra/superpowers)**（obra）--feature-dev 编排它的 5 个 skill：`brainstorming`、`writing-plans`、`subagent-driven-development`、`finishing-a-development-branch`、`test-driven-development`
- **[huashu-design](https://github.com/alchaincyf/huashu-design)**（MIT）--视觉 Phase 0.5 的默认 design skill。`npx skills add alchaincyf/huashu-design` 安装，或在 `.pm-hub/config.yaml` 里指向你自己的 design skill。不装也能用。
- Claude Code（支持子 Agent dispatch）

## 配置

pm-hub 默认有主见，但可通过 `.pm-hub/config.yaml` 配置。见 [templates/config.example.yaml](templates/config.example.yaml)：

```yaml
# Phase 0.5 视觉任务的 design skill。空 = 跳过 Phase 0.5。
# 默认 huashu-design（MIT，安装：npx skills add alchaincyf/huashu-design）。
design_skills:
  - huashu-design

# 索引用模块分类（替换硬编码列表）
modules: [web, api, cli, infra]

# 提交信息语言
commit_language: zh   # en | zh

# 分支策略
branch_strategy: trunk   # trunk（squash merge）| gitflow

# 合并后自动 push（默认关，多数团队不需要）
auto_push: false

# 进度 emoji 集（覆盖默认）
progress_emoji:
  idea: 💡
  design: 🎨
  implement: 🛠️
  deliver: 🚀
  verify: 📊
  done: ✅
```

## 不在范围

- pm-hub 不替代你的 issue 追踪器（Jira/Linear）。它是蓝图 + 工作流，不是 PM SaaS。
- pm-hub 不是 CI/CD 系统。它编排 Claude Code 子 Agent，不编排你的构建流水线。
- pm-hub 对**流程**有主见，对**技术栈**没主见。Vue/React/Python/Go 都行。

## License

MIT - 见 [LICENSE](LICENSE)。
