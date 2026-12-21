# Project Harness

Project Harness 是一个面向长期开发的 Codex Skill。它把当前任务、验收条件和交接信息留在项目里，让新会话可以接着上次的进度工作。日常小修改直接执行并验证，无需先建一套项目文档。

## 直接使用

安装后，在目标项目中显式调用 `$project-harness`。普通任务无需手动选择模式或运行初始化脚本。

| 你可以这样说 | Skill 会做什么 |
| --- | --- |
| `$project-harness 把帮助页的“返回首页”改成“回到首页”，验证一下。` | 检查相关文件，修改文案，运行必要检查，简要汇报结果。 |
| `$project-harness 继续上次的任务，完成剩余验收。` | 从活动任务指针定位任务，按需读取检查点，核对当前代码后继续。 |
| `$project-harness 继续 TASK-042，保留之前的失败记录。` | 直接查找指定任务，跟进未满足的条件，更新进度和证据。 |
| `$project-harness 今天先到这里，记录下一步。` | 保存已完成内容、阻塞原因、尝试次数和下一步操作。 |
| `$project-harness 先给出迁移方案，等我确认后再改数据。` | 按要求停在方案评审处。 |

### 什么时候会提问

Skill 优先查阅已有决定、代码和测试。可逆的实现细节沿用项目惯例。只有在关键选择缺少安全默认值、操作缺少授权，或你明确要求审批时，才暂停相关步骤。已知问题尽量合并询问，回答后直接继续。宿主的权限检查和项目自身的审批规则仍然有效。

例如，按钮间距可以参考同一页面的样式。取消订单是否自动退款，如果业务规则没有定义，就需要先确认。

## 安装与升级

将本仓库的整个 [project-harness 目录](project-harness/) 复制到 `<CODEX_HOME>/skills/project-harness/`，保留 `agents/`、`references/`、`scripts/` 和 `tests/`。默认位置是 `~/.codex/skills/project-harness/`。

首次安装可在本仓库根目录运行以下 PowerShell 命令。

```powershell
$homeDir = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$skills = Join-Path $homeDir 'skills'
$dest = Join-Path $skills 'project-harness'
if (Test-Path -LiteralPath $dest) { throw '已有安装，请先备份并核对本地改动。' }
New-Item -ItemType Directory -Path $skills -Force | Out-Null
Copy-Item -LiteralPath './project-harness' -Destination $dest -Recurse
```

**从旧版升级**时，先备份本地定制，再将新版 Skill 文件同步到原安装位置。新建 Codex 会话加载新版，必要时重启宿主。技能名称和脚本接口保持不变。已接入的项目沿用原有任务、检查点和证据，无需重新初始化。若项目的 `AGENTS.md` 固定了安装版本或要求额外确认，这些规则需要在项目内单独维护。

[调用配置](project-harness/agents/openai.yaml) 保持显式调用，未启用自动匹配。

## 跨会话如何恢复进度

1. 如果指定了任务编号，直接定位该任务。否则从 `PROJECT_STATE.md` 读取当前任务指针。
2. 在 `TASK_STATUS.md` 查找对应任务行和验收条件。Lite 项目直接读取 `TASK.md`。
3. 缺少上下文时再读取对应检查点、直接依赖和必要源码。用当前代码、工作区和测试结果核实历史记录。
4. 到达里程碑、遇到阻塞或交接时，记录会影响下次工作的变化。长日志保留链接，失败次数跨会话延续。

任务状态以任务记录为准，项目状态文件只负责导航。项目已有自定义目录时，遵循项目规则和现有路径。多人协作时避免并发覆盖同一份状态文件。

## 什么时候需要初始化

只有需要持久化跟踪，且现有记录无法满足需要时，再创建文档。**项目文档布局、当前任务风险和用户授权分别判断。** Full 项目中的文案修复仍可直接完成。涉及数据迁移等高风险操作时，应加强验证并核对授权。

| 文档布局 | 适用情况 | 初始化生成的主要文件 |
| --- | --- | --- |
| Lite | 跟踪一个任务 | `TASK.md` |
| Standard | 跨会话管理多个任务 | `PROJECT_BRIEF.md`、`TASK_STATUS.md`、`PROJECT_STATE.md`、`DECISIONS.md` |
| Full | 多阶段协作、契约管理或发布交接 | 在 Standard 基础上增加项目规则、开发计划、环境交接和契约、会话、证据目录 |

`--mode auto` 是初始化脚本的选项。它根据已有结构、风险和文件数量推断布局。日常任务无需调用它。调整任务验证强度不会自动迁移项目文档。

## 可选命令

以下示例在已安装 Skill 的目标项目根目录运行，使用 Python 3.10+。Git 可选。没有 Git 时只能核对文件系统中的事实。

```powershell
$homeDir = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$scripts = Join-Path $homeDir 'skills/project-harness/scripts'

# 检查项目，预览要创建的文件
python "$scripts/preflight.py" . --json
python "$scripts/init_harness.py" . --mode standard --dry-run

# 仅在需要新建 Standard 记录时执行
python "$scripts/init_harness.py" . --mode standard

# 以 Python 项目为例，替换为实际任务编号和验收命令
python "$scripts/run_verification.py" --task TASK-042 --project-root . --risk-level medium -- python -m unittest

# 将证据链接写入任务记录后再检查
python "$scripts/validate_harness.py" . --strict --json
```

初始化只生成模板，需根据实际需求填写。验证脚本检查记录的一致性，不执行验收命令。受跟踪任务标记为 `DONE` 前，需要满足验收条件并链接该任务成功的 JSON 验证记录。Full 布局包含 `REVIEW`、`DONE` 或 `BLOCKED` 任务时，还需要有效的检查点。

**保护已有工作。** 初始化默认跳过已有文件。`.harness-manifest.json` 保存生成基线。`--force` 仅替换仍有生成标记且基线匹配的文件，替换前会备份，不能用来迁移模式。多文件初始化可能部分完成，遇到 `PARTIAL_SCAFFOLD` 请先检查已写入的文件。不要在命令参数、日志或证据里放入凭据。

<details>
<summary>查看证据格式、输出捕获、覆盖保护和阻塞检查的详细规则</summary>

证据 JSON 应在审查后纳入版本控制，不应被全局忽略。请勿将原始日志、密钥和体积较大的诊断信息放入 Git。普通验证要求 `passed` 为布尔值，`exit_code` 为整数（不能是 bool/float）；`--strict` 还要求提供 schema 版本、非空命令列表、任务、工作目录，以及按顺序排列且带时区的时间戳。当存在 Task ID 时，Lite 会比较证据中的任务身份；新模板会包含该字段。没有 Task ID 的旧版 Lite 文件在手动升级前仍使用较弱的身份检查。

捕获功能使用固定的 4096 字节读取和每个流的固定大小字节缓冲区，不使用无界日志队列或无界行累积。控制台 stdout/stderr 保持分离且不脱敏；保存的片段会进行启发式脱敏，并限制为 4096 字节。被截断的片段可能缺少脱敏上下文，分享前请先检查。超时时的进程树清理是尽力而为，不构成隔离保证。

在 Windows 上，请明确使用适合该命令的可执行文件（例如使用 `npm.cmd`，不要依赖 shell 别名解析）。命令不会通过隐式 shell 运行。证据会保存命令参数，因此绝不要在命令行中传递凭据。默认情况下，命令输出只保留在终端，不会保存；添加 `--capture-output` 可保存经过脱敏的 head/tail 片段，每段最多 4KB。失败类别包括 `IMPLEMENTATION_FAILURE`、`VERIFICATION_FAILURE`、`EXTERNAL_BLOCKER`、`AUTHORIZATION_BLOCKER`、`PRODUCT_DECISION_BLOCKER`、`FLAKY_FAILURE`、`TIMEOUT` 和 `UNCLASSIFIED_FAILURE`；用户提供的类别只是诊断结果，并不自动构成证明。未初始化的项目会报告 `state: uninitialized`；普通检查会以退出码 0 返回状态发现结果，而 `--strict` 会在初始化前返回失败。

请查看 `CHANGELOG.md` 了解来源、安全限制和已知局限。证据没有签名，可能被编辑，也不会自动证明其时效性或产品已经通过验收。

### 证据布局和发布

新的 Lite 模板将 `## Evidence`（JSON 验证链接）与 `## Notes`（假设、阻塞项、普通引用）分开。明确为空的 Evidence 区域不会从 Notes 中补写内容。没有该区域的旧版 Lite 文档仍可以在 Notes 中使用 JSON 链接。混合使用 Lite/Standard 的任务记录会报告为 `MIXED_HARNESS_RECORDS`。带有任务索引和开发计划的旧版 Full 项目，即使没有 Mode 标记也可以被识别。

较短的捕获输出只会存储在 `*_head` 中；除非输出超过缓冲区限制，否则 `*_tail` 为空。执行前，明显符合 `sk-`、`ghp_` 和 `github_pat_` 凭据格式的参数会被拒绝；这只是启发式检查，不是完整的密钥检测器。

证据会先写入同目录的暂存文件并刷新，然后通过独占硬链接发布。不支持硬链接的文件系统会安全失败，并保留完整的暂存路径以便恢复。不会替换任何现有文件。手动恢复或删除 `.harness-evidence-*.tmp` 前，请先检查它。此仓库会忽略这些临时文件；工具不会自动修改被管理项目的 `.gitignore`，因此请在适当时将相同的忽略模式加入该文件。

Strict/Full 验证还会检查清单 schema 版本 `1`、受支持的模式、规范化的项目相对 POSIX 路径、64 位十六进制 SHA-256 格式、清单文件是否存在、路径边界，以及缺少基线的生成文档。由于正常的文档编辑是预期行为，哈希不匹配或缺少基线会被报告为警告；格式错误的清单、不支持的版本、路径错误、模式冲突和清单中列出的文件缺失则属于错误。这是基线/覆盖检查，不是防篡改签名。Strict 模式下，Standard/Full 的 BLOCKED 行要求填写 `reason: ...; next action: ...`；Lite Notes 遵循相同规则。证据记录包含 `capture_complete`、`tree_cleanup`、`publication_status`，以及（发布失败时）机器可读的摘要；保留的 `.harness-evidence-*.tmp` 是恢复材料，不是成功发布的证据文件。没有标记、模式或清单的普通项目文件会被视为有歧义，绝不会被静默初始化。

### Strict BLOCKED 检查

只有 `--strict` 会增加以下阻塞项检查，并且会一致应用于 Lite Notes 以及 Standard/Full 的阻塞项单元格：

- 缺少或为空的原因/行动字段：`BLOCKED_WITHOUT_ACTION`（空的阻塞记录仍保留为 `BLOCKED_WITHOUT_REASON`）。
- 明显只有占位词的行动，例如 `wait`、`pending`、`TBD`、`等待` 或 `待定`：`BLOCKED_ACTION_UNCLEAR`。大小写、简单的 Markdown 包装和末尾标点不会掩盖占位词。
- 字段可以使用分号或换行分隔。支持英文 `reason:` / `next action:` 以及中文 `原因：` / `下一步：`。不会仅因为行动内容较短就拒绝该内容。

示例：

```text
reason: API unavailable; next action: API owner restores endpoint and reruns contract test
原因：接口格式未确认；下一步：产品负责人确认响应字段
```

这是一项小型、确定性的格式/占位内容检查，不是自然语言理解。通过检查并不能证明负责人、依赖项或行动本身正确。更详细的项目策略仍需要人工审查。非严格模式的行为不变。

</details>

## 开发与检查

在本仓库根目录执行以下命令。运行脚本只需 Python 3.10+ 标准库，Ruff 仅用于开发检查。

```powershell
python -B -m unittest discover -s project-harness/tests -v
python -m compileall -q project-harness/scripts
python -m pip install ruff==0.17.6
python -m ruff check --no-cache project-harness
```

[持续集成](.github/workflows/validate.yml) 覆盖 Windows 和 Linux 上的 Python 3.10 与 3.12。脚本测试检查文件结构、覆盖保护、状态和证据等行为。评估对话体验时，建议另用两个独立会话试验一次小改动和一次断点续做，观察追问次数、读取范围和记录是否完整。

## 参考

- [Skill 入口](project-harness/SKILL.md) · [请求示例](project-harness/references/prompt-templates.md) · [何时需要提问](project-harness/references/questioning.md)
- [文档布局](project-harness/references/modes.md) · [文件职责](project-harness/references/artifact-contracts.md) · [任务与交接](project-harness/references/task-and-checkpoint.md)
- [验证与发布](project-harness/references/verification-and-release.md) · [平台检查](project-harness/references/adapters.md)
- [变更记录](CHANGELOG.md) · [健康检查与已知限制](HEALTH_REVIEW.md)
