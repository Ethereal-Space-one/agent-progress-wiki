# Agent Progress Wiki

整理现有项目文档、附件与 Agent 产物，为人保留清楚的阅读入口，为 Agent 留下可接续的任务和证据。支持按简体中文或英文初始化，也可规范后续的进展、需求、方案、测试和交付记录。

**[安装 Skill](#安装)** · [第一次使用](#第一次使用) · [目录结构](#目录结构)

## 安装

### 用 Skills CLI 安装（推荐）

在目标项目根目录运行，按提示选择宿主与安装范围。

```bash
npx skills add Ethereal-Space-one/agent-progress-wiki --skill agent-progress-wiki
```

这条命令跟随默认分支。需要固定版本时，使用下面的 Release ZIP。也可以先[在 skills.sh 查看](https://www.skills.sh/ethereal-space-one/agent-progress-wiki/agent-progress-wiki)。

### 手动安装 ZIP

从 [Release 页面](https://github.com/Ethereal-Space-one/agent-progress-wiki/releases/tag/v0.3.0) 下载 `agent-progress-wiki-v0.3.0.zip`，不要选自动生成的 Source code。解压后，将整个 `agent-progress-wiki/` 放入宿主的技能目录，再在目标项目打开新会话。

| 工具 | 用户级技能目录 | 调用 |
| --- | --- | --- |
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `~/.agents/skills/` | `$agent-progress-wiki` |
| [Claude Code](https://code.claude.com/docs/en/skills#choose-where-skills-load) | `~/.claude/skills/` | `/agent-progress-wiki` |
| [DeepSeek Harness](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/skills) | `~/.dsh/skills/` 或 `DSH_HOME` 下的 `skills/` | `/agent-progress-wiki` |

### DeepSeek Harness Web 插件

在 DSH Web 用 npm 安装插件（Codex 和 Claude Code 仍用上面的通用 Skill）：

```sh
dsh plugin --profile web add agent-progress-wiki-dsh@0.3.0
```

如果 npm 尚未同步，先使用 [GitHub Release](https://github.com/Ethereal-Space-one/agent-progress-wiki/releases/tag/v0.3.0) 中同版本的 DSH 压缩包。重启 Web profile 后选用 `/agent-progress-wiki`。[npm 包](https://www.npmjs.com/package/agent-progress-wiki-dsh/v/0.3.0) · [离线安装、卸载和版本说明](dsh/README.md)。

This project authorizes [DSH Plugin](https://dsh-plugin.org/) to list this repository and display its plugin information.

## 第一次使用

**只读试跑**，在已有资料的项目里发这一句：

> 使用 agent-progress-wiki。只读盘点当前项目的 README 和文档目录，告诉我应该从哪里开始读、哪些资料值得登记。不改名、不移动、不写文件。

**预期结果：** 给出阅读入口和拟登记资料，指出归属或引用不清的项，然后停下来。确认范围后，再用下方示例初始化或登记产物。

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

## 检查产物清单

对采用 v1 机器索引的 Wiki，可用随包附带的只读脚本核对「原件」与「证据」列是否分别匹配索引。脚本不访问外链，也不检查锚点或出版状态。旧索引和自定义表格仍可人工核对，不需要迁移。查看[命令与支持范围](skills/agent-progress-wiki/references/artifact-catalog.md)。

## 使用示例

**初始化 Wiki**

> 使用 agent-progress-wiki 初始化当前项目的 Wiki，采用简体中文。

**整理已有资料**

> 用 agent-progress-wiki 整理已有文档、附件和历史资料。更新人读首页、文件目录及释义和 Agent 接手索引。

**交付 Agent 产物**

> 把这次生成的报表、数据脚本和验证记录登记到项目产物清单，链接原件，并更新当前进展和接手说明。

**只读查看**

> 只查看这个项目的资料，指出一处正文和一处目录问题，给出修改建议。

## 兼容性与边界

上面的安装表分别列出了 Codex、Claude Code 和 DeepSeek Harness 的目录。Wiki 用普通 Markdown 和相对链接组织资料，不需要常驻服务。只读查看不应改动文件；整理时，依赖固定路径的工程文件默认链接原件，不为凑目录而搬动。

## 规范

- [技能入口](skills/agent-progress-wiki/SKILL.md)定义初始化、整理和文档更新的工作方式。
- [目录与语言规范](skills/agent-progress-wiki/references/wiki-format.md)列出中英文结构的逐项对应。
- [产物清单与机器索引](skills/agent-progress-wiki/references/artifact-catalog.md)给出登记字段和 JSON 示例。
- [常用文档结构](skills/agent-progress-wiki/references/document-patterns.md)给出进展、方案、测试、发布和需求的建议章节。
