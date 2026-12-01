# My General Skills

这是用于保存个人 Codex Skills 的通用仓库。

## 当前 Skill

### `project-harness`

`project-harness` 用于把一个新项目或正在开发的项目，组织成**需求澄清、仓库记忆层、可验收任务、跨会话交接和阶段发布**的完整工作流。

它解决的主要问题：

- 不在需求未明确时盲目编写业务代码；
- 不依赖聊天记录保存项目状态；
- 不让模型每次遍历整个仓库；
- 不把一个过大的目标一次性塞进同一个会话；
- 不把部分实现误标为完成；
- 不因新开会话而丢失任务进度、失败次数和下一步动作。

## 安装

将需要的 Skill 目录复制到 Codex 的 Skills 目录，例如：

```text
<CODEX_HOME>/skills/project-harness/
```

本机默认安装位置通常是：

```text
C:\Users\<用户名>\.codex\skills\project-harness\
```

安装后建议新开一个 Codex 会话，使 Skill 列表重新加载。

## 使用方式

### 新项目初始化

```text
使用 $project-harness，进入 bootstrap 模式。

项目目录：<项目路径>

先分析项目并通过有限轮次的 grilling me 澄清目标、MVP、非目标、约束和验收标准。
暂时不要编写业务代码、提交或推送。
确认需求后，再创建仓库记忆层、任务计划、契约目录和第一个任务建议。
```

### 执行单个任务

```text
使用 $project-harness，进入 task 模式。

项目目录：<项目路径>
本次唯一任务：<任务编号和名称>

先检查实时 Git 状态，读取项目状态卡、活动 checkpoint、任务验收条件和直接上下游契约。
只实现并验收这个垂直目标，完成后停止，不自动开始下一个任务。
```

### 换电脑或新会话恢复

```text
使用 $project-harness，进入 handoff 模式。

项目目录：<项目路径>

重新核对实时 Git、工具链、依赖和干净副本假设。
读取当前状态卡和活动 checkpoint。
区分已验证事实、历史记录和待复验内容，报告下一步精确动作。
```

### 任务或阶段审查

```text
使用 $project-harness，进入 review 模式。

项目目录：<项目路径>
审查：<任务或阶段>

对照验收契约和当前证据，检查状态过期、证据缺失、范围扩大、契约冲突和最小修正方案。
除非明确要求，不修改业务代码。
```

## 推荐的仓库记忆层

Skill 会根据项目情况创建或维护以下类型的文件。文件名可以沿用已有项目约定，不要求所有项目完全相同。

| 文件或目录 | 作用 |
|---|---|
| `AGENTS.md` | 稳定工作规则、架构边界、验证入口和文档导航 |
| `PROJECT_BRIEF.md` | 项目目的、用户、MVP、非目标和成功标准 |
| `DEVELOPMENT_PLAN.md` | 阶段、依赖、任务契约和集成门禁 |
| `TASK_STATUS.md` | 唯一任务状态台账 |
| `PROJECT_STATE.md` | 当前阶段、活动目标、阻塞和恢复指针 |
| `DECISIONS.md` | 持久化架构决策及其理由 |
| `docs/contracts/` | API、Schema、所有权、不变量和兼容性契约 |
| `docs/sessions/` | 单任务 checkpoint 和跨会话交接 |
| `docs/evidence/` | 验收摘要、命令、版本、退出码和证据链接 |
| `ENVIRONMENT_HANDOFF.md` | 换电脑或换环境时的恢复说明 |

核心原则是：

```text
Skill 保存“如何工作”
仓库文档保存“这个项目是什么、现在做到哪里”
代码和测试证明“实际实现和验证了什么”
```

## 工作流原则

1. 先澄清高影响需求，再制定计划；低风险细节可以记录假设。
2. 一个会话默认只处理一个连贯、可验收的垂直目标。
3. 任务之间通过接口契约、Schema、代码和测试连接。
4. 会话之间通过 `PROJECT_STATE.md` 和 checkpoint 交接。
5. 先搜索符号和读取最小相关文件，再沿具体依赖扩大阅读。
6. 区分已实现、已验证、已提交、已推送和目标环境已验收。
7. 失败要记录根因和重试次数，不能靠放宽测试或修改期望值掩盖。
8. 任务完成后进行直接集成验证，阶段结束后进行阶段门禁，最后再做整体产品验收。
9. 不覆盖用户已有修改，不修改全局配置，不强制推送。
10. 新开会话不能重置失败次数，也不能绕过阻塞任务。

## 目录结构

```text
project-harness/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── artifact-contracts.md
│   ├── prompt-templates.md
│   ├── questioning.md
│   ├── task-and-checkpoint.md
│   └── verification-and-release.md
└── scripts/
    ├── init_harness.py
    └── validate_harness.py
```

### 辅助脚本

在项目根目录初始化通用记忆层：

```powershell
python project-harness/scripts/init_harness.py <项目目录>
```

脚本默认不会覆盖已经存在的文件。使用 `--force` 前应先备份并审查现有文档。

检查记忆层的最小结构和状态表：

```powershell
python project-harness/scripts/validate_harness.py <项目目录>
```

## 边界和限制

- 这是一个工作流 Skill，不是自动替代用户决策的 Agent。
- Skill 不会自动保证每个任务都应新开会话；它提供切换建议和仓库交接机制。
- Skill 不会因为任务编号存在就自动扩大实现范围。
- 项目特有的需求、架构、工具链和验收标准必须写入项目仓库，不能只放在 Skill 中。
- 提交、推送、删除、发布等外部变更仍需遵守用户授权和项目规则。

## 验证

本 Skill 已通过：

- Skill frontmatter 结构验证；
- Python 脚本语法检查；
- 新目录初始化测试；
- 重复初始化不覆盖已有文件测试；
- 记忆层结构校验测试。
