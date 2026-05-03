# pm-hub

> PM-as-hub orchestration for Claude Code: requirement lifecycle,
> complexity-tiered feature delivery, and exception flow - one closed loop.

[English](README.md) | [中文](README.zh.md)

[Methodology](docs/methodology.md) · [Example PM.md](examples/PM.md) · [Case study](docs/case-study.md)

## Why

Most Claude Code skill collections are **toolboxes** - `brainstorming`,
`writing-plans`, `subagent-driven-development` are excellent in isolation,
but nothing orchestrates them into a state machine with:

- **Complexity-based scaling** - a 1-line typo fix and a cross-module refactor
  should not run the same 7-phase pipeline.
- **A single source of truth** that ties every feature and every bug fix back
  to a product requirement, with bidirectional write-back.

pm-hub is the **orchestration layer** that fills both gaps. Three skills,
one blueprint:

| Skill | Trigger | Role |
|---|---|---|
| **pm** | `/pm` | Maintains `PM.md` - 3-layer blueprint (positioning / user stories / requirements). The hub. |
| **feature-dev** | `/feature` | Multi-agent pipeline: brainstorm -> spec -> review -> implement -> QA -> merge. Dispatch depth scales with complexity: T1 ~3, T2 ~5, T3 ~7+. |
| **dealEx** | `/dealEx` | Exception flow with **dynamic** complexity judgment (L1/L2/L3 decided *after* root-cause) and a promotion mechanism that preserves prior findings. |

Every feature and every bug fix writes back to `PM.md`. The blueprint stays live.

Read the [methodology](docs/methodology.md) for the full thesis.

## What's different

| Dimension | spec-kit | superpowers | pm-hub |
|---|---|---|---|
| Spec-driven development | ✅ | partial | ✅ |
| Complexity tiering (trim flow by size) | ❌ | ❌ | ✅ T1/T2/T3 + L1/L2/L3 |
| Requirement ↔ feature ↔ exception closed loop | ❌ | ❌ | ✅ |
| Dynamic complexity (post-root-cause) | ❌ | ❌ | ✅ |
| Bug flow as first-class citizen | ❌ | ❌ | ✅ |
| Self-hosted kanban + timeline heatmap | ❌ | ❌ | ✅ zero-dep |

## Battle-tested

pm-hub runs a single-developer workbench with **100+ shipped features and
30+ resolved exceptions** over 4 months. Every feature folder carries
spec + acceptance criteria + QA report; every exception carries root-cause
+ fix + verification. Not a demo project.

See [docs/case-study.md](docs/case-study.md) for the full numbers and
sample artifacts. *(case study TODO)*

## Quickstart

```bash
# 1. Copy skills into your project
cp -r skills/* .claude/skills/

# 2. Install prerequisite: superpowers (provides 5 skills feature-dev orchestrates)
#    https://github.com/obra/superpowers

# 3. (Optional) Install huashu-design for the visual Phase 0.5
npx skills add alchaincyf/huashu-design

# 4. Initialize your PM.md (greenfield or brownfield)
/pm init

# 5. Develop a feature
/feature I want to add dark mode to the dashboard

# 6. Handle an exception
/dealEx the dashboard shows 500 on /api/weather
```

See [examples/PM.md](examples/PM.md) for what a finished blueprint looks like.

## Dependencies

- **[superpowers](https://github.com/obra/superpowers)** (obra) - feature-dev
  orchestrates 5 of its skills:
  `brainstorming`, `writing-plans`, `subagent-driven-development`,
  `finishing-a-development-branch`, `test-driven-development`
- **[huashu-design](https://github.com/alchaincyf/huashu-design)** (MIT) -
  the default design skill for the visual Phase 0.5. Install with
  `npx skills add alchaincyf/huashu-design`, or point
  `.pm-hub/config.yaml` at your own design skill. pm-hub works without one.
- Claude Code with subagent dispatch support

## Configuration

pm-hub is opinionated by default but configurable via `.pm-hub/config.yaml`.
See [templates/config.example.yaml](templates/config.example.yaml):

```yaml
# Design skills for Phase 0.5 (visual tasks). Empty = skip Phase 0.5.
# huashu-design is the default (MIT, install via `npx skills add alchaincyf/huashu-design`).
design_skills:
  - huashu-design

# Module taxonomy for indexes (replaces hardcoded list)
modules: [web, api, cli, infra]

# Commit message language
commit_language: en   # en | zh

# Branch strategy
branch_strategy: trunk   # trunk (squash merge) | gitflow

# Auto push after merge (default: off, most teams don't want this)
auto_push: false

# Progress emoji set (override the defaults)
progress_emoji:
  idea: 💡
  design: 🎨
  implement: 🛠️
  deliver: 🚀
  verify: 📊
  done: ✅
```

## What's NOT in scope

- pm-hub does not replace your issue tracker (Jira/Linear). It's a
  blueprint + workflow, not a PM SaaS.
- pm-hub is not a CI/CD system. It orchestrates Claude Code subagents,
  not your build pipeline.
- pm-hub is opinionated about *flow*, not *stack*. Vue/React/Python/Go
  all work.

## License

MIT - see [LICENSE](LICENSE).
