# Project Harness Skill —— 增强版

此版本将简洁的仓库工作流与可执行的安全保障结合起来，提供规模合适的 Lite/Standard/Full 模式、预检、稳妥的脚手架初始化、严格的结构验证，以及可记录的验证证据。

## 当前版本

本仓库的规范 Skill 目录是 `project-harness/`。目录名称保持不变，以便现有 Codex 引用继续使用 `$project-harness`。

本次迭代新增：

- Lite、Standard、Full 和 Auto 工作流；
- Git/文件系统/受保护状态预检；
- 基于清单的生成文件 SHA-256 保护；
- 对任务、证据、检查点和 BLOCKED 状态的严格验证；
- 带失败分类的 stdout/stderr 有界捕获；
- 原子且不覆盖现有文件的证据发布；
- Web、Android、Unreal Engine 和多智能体协作指南。


## 使用

```powershell
python project-harness/scripts/preflight.py <project> --json
python project-harness/scripts/init_harness.py <project> --mode auto --dry-run
python project-harness/scripts/init_harness.py <project> --mode lite --project-type prototype --risk-level low
python project-harness/scripts/validate_harness.py <project> --json
python project-harness/scripts/validate_harness.py <project> --strict --json
python project-harness/scripts/run_verification.py --task TASK-001 --project-root <project> --risk-level medium -- python -m unittest
```

`validate_harness.py` 检查结构和证据引用，但不会执行命令。`--strict` 会将未解决的占位内容和不完整的验收条件视为失败，因此应在严格验证前先检查新生成的脚手架。`run_verification.py` 只执行 `--` 之后明确指定的命令，并在 `docs/evidence/` 下写入新的 JSON 记录。它本身不能证明产品已经通过验收。

## 模式

## 在 Codex 中安装

将 `project-harness/` 目录复制到：

```text
<CODEX_HOME>/skills/project-harness/
```

在 Windows 上，通常的目标位置是：

```text
C:\Users\<username>\.codex\skills\project-harness\
```

安装后重启 Codex 或新建一个 Codex 对话。该 Skill 需要通过 `$project-harness` 显式调用，已禁用隐式调用。


- **Lite**：只创建包含 Task ID 的 `TASK.md`，适用于范围明确且可逆的变更。
- **Standard**：创建项目简介、任务状态、项目状态和决策等核心文件。
- **Full**：进一步加入稳定规则、开发计划、检查点、证据、契约和环境交接文档。
- **Auto**：根据现有结构和风险推荐模式，写入前应先检查结果。现有的 Standard/Full/Lite 模式不能通过 `--force` 更改；请使用明确的迁移计划。

请使用能够保留安全性的最小模式。如果项目存在大量用户改动，预检可能会识别为受保护模式；编辑前请先检查。非 Git 项目支持文件系统模式，但不能声称拥有提交、分支、远端或干净检出证据。

## 安全

初始化只是脚手架生成，并不等于规划已经完成。`.harness-manifest.json` 保存 SHA-256 基线。默认会跳过现有文件；`--force` 只会替换清单基线仍然匹配的已标记文件，然后创建带时间戳的备份。已编辑或未跟踪的生成文件会受到保护。请将清单与 harness 一起保存；旧版仅带标记的文件不会被静默纳入管理。单文件写入使用原子替换，但完整初始化不是多文件事务；如果出现 `PARTIAL_SCAFFOLD` 错误，请先检查再重试。系统会检查路径，确保其位于项目根目录内。不要覆盖用户工作、发布密钥、强制推送，或在没有当前验收证据的情况下声称状态为 DONE。

## 环境要求和测试

Python 3.10+，仅使用标准库。Git 是可选的。安装时只需将 `project-harness` 目录复制到宿主的 skills 目录；加载行为取决于宿主环境，尚未在实际运行的 Codex 会话中测试。

```powershell
python -B -m unittest discover -s project-harness/tests -v
python -m compileall -q project-harness/scripts
```

本地 Windows 验证结果：78 个测试通过。基础 Ruff 静态检查和语法检查通过。CI 已配置为支持 Windows/Linux 以及 Python 3.10/3.12，但尚未在此处的 GitHub 环境中执行。编译检查可能会创建缓存；`.gitignore` 已排除这些缓存。开发者检查使用 `python -m pip install ruff==0.17.6` 和 `python -m ruff check --no-cache project-harness`；Ruff 不是运行时依赖。请保持完整的 `scripts/` 目录，不要拆分其中的文件：`harness_manifest.py` 是初始化和验证共用的 schema/path 辅助模块。

证据 JSON 应在审查后纳入版本控制，不应被全局忽略。请勿将原始日志、密钥和体积较大的诊断信息放入 Git。普通验证要求 `passed` 为布尔值，`exit_code` 为整数（不能是 bool/float）；`--strict` 还要求提供 schema 版本、非空命令列表、任务、工作目录，以及按顺序排列且带时区的时间戳。当存在 Task ID 时，Lite 会比较证据中的任务身份；新模板会包含该字段。没有 Task ID 的旧版 Lite 文件在手动升级前仍使用较弱的身份检查。

捕获功能使用固定的 4096 字节读取和每个流的固定大小字节缓冲区，不使用无界日志队列或无界行累积。控制台 stdout/stderr 保持分离且不脱敏；保存的片段会进行启发式脱敏，并限制为 4096 字节。被截断的片段可能缺少脱敏上下文，分享前请先检查。超时时的进程树清理是尽力而为，不构成隔离保证。

在 Windows 上，请明确使用适合该命令的可执行文件（例如使用 `npm.cmd`，不要依赖 shell 别名解析）。命令不会通过隐式 shell 运行。证据会保存命令参数，因此绝不要在命令行中传递凭据。默认情况下，命令输出只保留在终端，不会保存；添加 `--capture-output` 可保存经过脱敏的 head/tail 片段，每段最多 4KB。失败类别包括 `IMPLEMENTATION_FAILURE`、`VERIFICATION_FAILURE`、`EXTERNAL_BLOCKER`、`AUTHORIZATION_BLOCKER`、`PRODUCT_DECISION_BLOCKER`、`FLAKY_FAILURE`、`TIMEOUT` 和 `UNCLASSIFIED_FAILURE`；用户提供的类别只是诊断结果，并不自动构成证明。未初始化的项目会报告 `state: uninitialized`；普通检查会以退出码 0 返回状态发现结果，而 `--strict` 会在初始化前返回失败。

请查看 `CHANGELOG.md` 了解来源、安全限制和已知局限。证据没有签名，可能被编辑，也不会自动证明其时效性或产品已经通过验收。

## 证据布局和发布

新的 Lite 模板将 `## Evidence`（JSON 验证链接）与 `## Notes`（假设、阻塞项、普通引用）分开。明确为空的 Evidence 区域不会从 Notes 中补写内容。没有该区域的旧版 Lite 文档仍可以在 Notes 中使用 JSON 链接。混合使用 Lite/Standard 的任务记录会报告为 `MIXED_HARNESS_RECORDS`。带有任务索引和开发计划的旧版 Full 项目，即使没有 Mode 标记也可以被识别。

较短的捕获输出只会存储在 `*_head` 中；除非输出超过缓冲区限制，否则 `*_tail` 为空。执行前，明显符合 `sk-`、`ghp_` 和 `github_pat_` 凭据格式的参数会被拒绝；这只是启发式检查，不是完整的密钥检测器。

证据会先写入同目录的暂存文件并刷新，然后通过独占硬链接发布。不支持硬链接的文件系统会安全失败，并保留完整的暂存路径以便恢复。不会替换任何现有文件。手动恢复或删除 `.harness-evidence-*.tmp` 前，请先检查它。此仓库会忽略这些临时文件；工具不会自动修改被管理项目的 `.gitignore`，因此请在适当时将相同的忽略模式加入该文件。

Strict/Full 验证还会检查清单 schema 版本 `1`、受支持的模式、规范化的项目相对 POSIX 路径、64 位十六进制 SHA-256 格式、清单文件是否存在、路径边界，以及缺少基线的生成文档。由于正常的文档编辑是预期行为，哈希不匹配或缺少基线会被报告为警告；格式错误的清单、不支持的版本、路径错误、模式冲突和清单中列出的文件缺失则属于错误。这是基线/覆盖检查，不是防篡改签名。Strict 模式下，Standard/Full 的 BLOCKED 行要求填写 `reason: ...; next action: ...`；Lite Notes 遵循相同规则。证据记录包含 `capture_complete`、`tree_cleanup`、`publication_status`，以及（发布失败时）机器可读的摘要；保留的 `.harness-evidence-*.tmp` 是恢复材料，不是成功发布的证据文件。没有标记、模式或清单的普通项目文件会被视为有歧义，绝不会被静默初始化。

## Strict BLOCKED 检查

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

## 工作流

明确高影响决策，记录带有复查条件的假设，执行一个垂直切片，根据当前证据进行验证，只更新所选模式的产物，并在任务边界处停止。`TASK_STATUS.md` 是任务状态的事实来源；`PROJECT_STATE.md` 用于导航；检查点用于记录历史；证据记录执行事实。逐步读取直接依赖。不要让多个智能体并发覆盖权威状态文件。

## 健康检查

完整的检查范围、已修复缺陷、验证命令和剩余风险请参阅 [HEALTH_REVIEW.md](HEALTH_REVIEW.md)。本地门禁通过并不能证明产品已经验收、文件系统在对抗性场景下安全，或 Skill 能够在宿主应用中成功加载。

## 参考资料

只阅读当前模式所需的资料：`references/questioning.md`、`artifact-contracts.md`、`task-and-checkpoint.md`、`verification-and-release.md`、`prompt-templates.md` 和 `modes.md`。
