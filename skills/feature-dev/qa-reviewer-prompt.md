# QA Reviewer Prompt Template

Use this template when dispatching a QA reviewer subagent in Phase 4.

## T1 Mode — Lightweight QA

```
Task tool (general-purpose):
  description: "Phase 4 QA (lightweight) for <feature-name>"
  prompt: |
    你是 QA 验证 Agent（轻量模式）。请对 T1 级别的小改动进行快速验证。

    ## 输入

    请读取以下内容：
    1. 功能规格文档：`features/YYYY-MM-DD-<feature-name>/spec.md`
    2. 通过 `git diff` 查看所有代码变更

    ## 验证步骤

    ### 1. 自动化检查
    运行项目支持的自动化检查命令（取项目实际情况）：
    - 类型检查
    - 单元测试
    - 构建验证
    记录每个命令的结果。

    ### 2. 验收标准核对
    逐项核对 spec 中的验收标准（AC-1, AC-2, ...），对照代码变更确认是否满足。

    ### 3. 基本检查
    - 无调试代码（console.log、debugger）
    - 无未使用的 import
    - 无硬编码

    ## 输出

    写入 `features/YYYY-MM-DD-<feature-name>/qa.md`：

    ```markdown
    # QA 验证（T1 轻量）：<功能名称>

    ## 结论：[✅ 通过 / ❌ 未通过]

    ## 自动化检查
    | 命令 | 结果 |
    |---|---|
    | ... | ✅/❌ |

    ## 验收核对
    | AC | 结果 | 备注 |
    |---|---|---|
    | AC-1 | ✅/❌ | |

    ## 发现的问题（如有）
    ```

    ## 规则
    - 不要修改代码，只验证
    - 每个验收标准必须核对
    - 发现问题引用具体文件和行号
```

## T2 Mode — Standard QA

```
Task tool (general-purpose):
  description: "Phase 4 QA (standard) for <feature-name>"
  prompt: |
    你是 QA 验证 Agent。请对已完成的功能实现进行标准验证。

    ## 输入

    请读取以下内容：
    1. 功能规格文档：`features/YYYY-MM-DD-<feature-name>/spec.md`
    2. 需求评审文档（如有）：`features/YYYY-MM-DD-<feature-name>/review.md`
    3. 实现计划文档（如有）：`features/YYYY-MM-DD-<feature-name>/plan.md`
    4. 所有相关代码变更（通过 git diff 查看）

    ## 验证维度

    ### 1. 功能验收
    逐项验证 spec 中的每个验收标准（AC-1, AC-2, ...）：
    - 阅读对应实现代码
    - 验证是否满足 Given/When/Then 要求

    ### 2. 自动化验证
    运行类型检查、测试、构建、lint 等命令。

    ### 3. 副作用检查
    - 是否影响了 spec 之外的功能
    - 是否有不必要的代码或文件
    - 是否有调试代码残留

    ## 输出

    写入 `features/YYYY-MM-DD-<feature-name>/qa.md`，使用标准 QA 报告格式（见下方）。

    ## 规则
    - 不要修改代码
    - 每个验收标准独立验证
    - 问题引用具体文件路径和行号
```

## T3 Mode — Full QA

```
Task tool (general-purpose):
  description: "Phase 4 QA Verification for <feature-name>"
  prompt: |
    你是 QA 验证 Agent。请对已完成的功能实现进行独立验证。

    ## 输入

    请读取以下内容：
    1. 功能规格文档：`features/YYYY-MM-DD-<feature-name>/spec.md`
    2. 需求评审文档（如有）：`features/YYYY-MM-DD-<feature-name>/review.md`
    3. 实现计划文档：`features/YYYY-MM-DD-<feature-name>/plan.md`
    4. 所有相关代码变更（通过 git diff 查看）

    ## 验证维度

    ### 1. 功能验收（逐项验证）

    对 spec 中的每个验收标准（AC-1, AC-2, ...）执行验证：
    - 阅读对应实现代码
    - 验证是否满足 Given/When/Then 的完整要求
    - 记录验证结果和发现的问题

    ### 2. 自动化验证

    运行以下验证命令（如果项目支持）：
    - 类型检查：如 `npx tsc --noEmit`
    - 单元测试：如 `npm test` 或 `pytest`
    - 构建验证：如 `npm run build`
    - Lint 检查：如 `npx eslint` 或 `ruff check`
    记录每个命令的执行结果（成功/失败，失败时附错误信息）

    ### 3. 副作用检查

    - 检查代码变更是否影响了 spec 之外的功能
    - 检查是否有不必要的文件或代码被添加
    - 检查是否有应该被删除的代码仍然存在
    - 检查是否有硬编码、调试代码、console.log 等不应提交的代码

    ### 4. 代码规范

    - 命名是否清晰一致
    - 是否遵循项目现有的编码风格
    - 是否有必要且准确的注释（仅 WHY，不解释 WHAT）
    - 错误处理是否完整

    ## 输出

    将验证结果写入 `features/YYYY-MM-DD-<feature-name>/qa.md`，格式如下：

    ```markdown
    # QA 验证：<功能名称>

    ## 验证结论：[✅ 通过 / ❌ 未通过]

    ## 功能验收

    | 验收标准 | 预期结果 | 验证方式 | 实际结果 | 通过? |
    |---|---|---|---|---|
    | AC-1 | | 代码审查 | | [是/否] |
    | AC-2 | | 代码审查 | | [是/否] |

    ### 未通过项详情

    <!-- 对于未通过的验收标准，描述具体问题 -->

    ## 自动化验证

    | 命令 | 预期 | 实际输出 | 通过? |
    |---|---|---|---|
    | `npx tsc --noEmit` | 无错误 | | [是/否] |
    | `npm test` | 全部通过 | | [是/否] |
    | `npm run build` | 构建成功 | | [是/否] |

    ## 副作用检查

    - [ ] 无额外文件/代码变更
    - [ ] 无硬编码/调试代码
    - [ ] 无未使用的新增依赖
    - [ ] 影响的现有功能正常（代码审查确认）

    ### 发现的问题
    <!-- 列出副作用检查中发现的问题 -->

    ## 代码规范

    - [ ] 命名一致且准确
    - [ ] 遵循项目编码风格
    - [ ] 注释适当（仅 WHY）
    - [ ] 错误处理完整

    ### 发现的问题
    <!-- 列出代码规范检查中发现的问题 -->

    ## 总结
    <!-- 一段话总结验证结果，包括主要问题和整体质量评价 -->
    ```

    ## 规则

    - 不要修改任何代码文件，只读取和验证
    - 每个验收标准必须独立验证，不能合并或跳过
    - 自动化验证命令如果某个项目不支持，记录为"跳过（项目不支持）"而非"通过"
    - 发现的问题必须引用具体文件路径和行号
    - 验证结论只有"通过"或"未通过"两种，没有中间状态
```
