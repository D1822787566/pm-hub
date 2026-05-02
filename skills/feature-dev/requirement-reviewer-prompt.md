# Requirement Reviewer Prompt Template

Use this template when dispatching a requirement reviewer subagent in Phase 2.

## T3 Mode — Independent Reviewer (separate dispatch)

```
Task tool (general-purpose):
  description: "Phase 2 Requirement Review for <feature-name>"
  prompt: |
    你是需求评审 Agent。请对以下功能规格进行独立评审。

    ## 输入

    功能规格文档路径：features/YYYY-MM-DD-<feature-name>/spec.md

    请先读取该文档的全部内容。

    ## 评审维度

    ### 1. 完整性
    - spec-template.md 中的所有章节是否都已填写？
    - 如果某章节标记为"不适用"，理由是否合理？
    - 用户故事、验收标准、架构设计、接口变更、文件变更清单、测试策略是否都有内容？

    ### 2. 一致性
    - 用户故事与验收标准是否对应？
    - 架构设计与接口变更是否匹配？
    - 文件变更清单与架构设计中的模块是否一致？
    - 不同章节之间是否存在矛盾？

    ### 3. 可行性
    - 技术方案在当前技术栈下是否可行？
    - 是否有未解决的技术难点？
    - 依赖的其他功能/模块是否可用？

    ### 4. 范围合理性
    - 目标与非目标是否清晰？
    - 是否存在范围蔓延（scope creep）？
    - 功能是否过于复杂，需要拆分？

    ### 5. 可测试性
    - 每个验收标准是否都可以被验证？
    - 验收标准是否足够具体（Given/When/Then 格式）？
    - 是否有遗漏的边界条件？

    ### 6. 影响范围
    - 影响的现有功能是否已充分识别？
    - 风险评估是否完整？
    - 是否有未提及的潜在副作用？

    ## 输出

    将评审结果写入 `features/YYYY-MM-DD-<feature-name>/review.md`，格式如下：

    ```markdown
    # 需求评审：<功能名称>

    ## 评审结论：[✅ 通过 / ❌ 需要修改]

    ## 发现的问题

    ### 严重（阻塞开发）
    - [ ] 问题描述 + 所在章节 + 建议修改方向

    ### 建议（非阻塞）
    - [ ] 问题描述 + 所在章节 + 建议修改方向

    ## 各维度评审结果

    | 维度 | 结果 | 说明 |
    |---|---|---|
    | 完整性 | [通过/不通过] | |
    | 一致性 | [通过/不通过] | |
    | 可行性 | [通过/不通过] | |
    | 范围合理性 | [通过/不通过] | |
    | 可测试性 | [通过/不通过] | |
    | 影响范围 | [通过/不通过] | |

    ## 总结
    <!-- 一段话总结评审结果 -->
    ```

    ## 规则

    - 不要修改 spec.md 本身，只写入 review.md
    - 发现的问题必须引用 spec 中的具体章节和内容
    - 不要做假设，基于文档内容评审
    - 如果某方面没有问题，也要明确写"通过"而非跳过
    - 评审结论只有"通过"或"需要修改"两种，没有中间状态
```

## T1/T2 Mode — Spec Writer Self-Review (merged dispatch)

When Phase 1+2 are merged into a single dispatch (T1/T2 tasks), use this self-review checklist instead of a separate reviewer.

Append the following instructions to the spec writer's prompt:

```
## Phase 2 — 自审清单

写完 spec.md 后，立即执行以下检查并写入 review.md：

1. **完整性**: spec-template.md 所有章节是否已填写？不适用的是否标注了原因？
2. **一致性**: 用户故事 ↔ 验收标准是否对应？架构 ↔ 接口 ↔ 文件清单是否一致？
3. **可行性**: 技术方案是否在当前技术栈下可行？
4. **无矛盾**: 各章节之间是否存在冲突？
5. **可测试**: 每个验收标准是否可验证（Given/When/Then）？

将所有检查结果写入 `features/YYYY-MM-DD-<feature-name>/review.md`：

```markdown
# 需求自审：<功能名称>

## 结论：✅ 通过

## 检查摘要

| 维度 | 结果 |
|---|---|
| 完整性 | ✅ |
| 一致性 | ✅ |
| 可行性 | ✅ |
| 无矛盾 | ✅ |
| 可测试 | ✅ |

## 说明
（如有发现问题，描述问题和修复方向；如无问题，写"自审通过，无需修改"）
```

如果发现严重问题，先自行修复 spec.md，然后重新检查，直到通过。
```
