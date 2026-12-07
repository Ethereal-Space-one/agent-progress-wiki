# Agent Progress Wiki

整理现有项目文档、附件与 Agent 产物，为人保留清楚的阅读入口，为 Agent 留下可接续的任务和证据。支持按简体中文或英文初始化，也可规范后续的进展、需求、方案、测试和交付记录。

**[安装 Skill](#安装)** · [目录结构](#目录结构) · [使用示例](#使用示例)

## 安装

### 用 Skills CLI 安装

在目标项目根目录运行，按提示选择宿主与安装范围。

```bash
npx skills add Ethereal-Space-one/agent-progress-wiki --skill agent-progress-wiki
```

固定版本时可在仓库名后加 `@v0.2.0`。 [Skills CLI 命令](https://github.com/vercel-labs/skills/blob/main/docs/commands.md)

### 手动安装 ZIP

从 [Releases](https://github.com/Ethereal-Space-one/agent-progress-wiki/releases/latest) 下载 `agent-progress-wiki-v<版本号>.zip`。解压后，将整个 `agent-progress-wiki/` 放入宿主的技能目录，再在目标项目打开新会话。

| 工具 | 用户级技能目录 | 调用 |
| --- | --- | --- |
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `~/.agents/skills/` | `$agent-progress-wiki` |
| [Claude Code](https://code.claude.com/docs/en/skills#choose-where-skills-load) | `~/.claude/skills/` | `/agent-progress-wiki` |
| [DeepSeek Harness](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/skills) | `~/.dsh/skills/` 或 `DSH_HOME` 下的 `skills/` | `/agent-progress-wiki` |

## 目录结构

初始化时选择简体中文或英文。首页和文件目录在项目根目录，常用资料进入一层文件夹。

| 用途 | 简体中文 | English |
| --- | --- | --- |
| 人读首页 | `README for human.md` | `README for human.md` |
| 文件目录及释义 | `文件目录及释义.md` | `file-directory-for-human.md` |
| 项目文档和产物清单 | `项目文档/` | `project-docs/` |
| Agent 接手与机器索引 | `机器接手/` | `agent-handoff/` |
| 附件和验证原件入口 | `附件与证据/` | `attachments-and-evidence/` |

同一任务的文档、代码、数据、媒体、交付件和测试或发布证据，可在产物清单里一起查找。清单链接各自原件，机器索引使用对应的文档与产物 ID。技术路径按项目约定维护。

## 使用示例

**初始化 Wiki**

> 使用 agent-progress-wiki 初始化当前项目的 Wiki，采用简体中文。

**整理已有资料**

> 用 agent-progress-wiki 整理已有文档、附件和历史资料。更新人读首页、文件目录及释义和 Agent 接手索引。

**交付 Agent 产物**

> 把这次生成的报表、数据脚本和验证记录登记到项目产物清单，链接原件，并更新当前进展和接手说明。

**只读查看**

> 只查看这个项目的资料，指出一处正文和一处目录问题，给出修改建议。

## 规范

- [技能入口](skills/agent-progress-wiki/SKILL.md)定义初始化、整理和文档更新的工作方式。
- [目录与语言规范](skills/agent-progress-wiki/references/wiki-format.md)列出中英文结构的逐项对应。
- [产物清单与机器索引](skills/agent-progress-wiki/references/artifact-catalog.md)给出登记字段和 JSON 示例。
- [常用文档结构](skills/agent-progress-wiki/references/document-patterns.md)给出进展、方案、测试、发布和需求的建议章节。
