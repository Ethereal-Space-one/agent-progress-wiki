# Agent Progress Wiki

把散落的项目资料整理到能阅读、能核对、能接着更新。Agent 在你的项目目录里整理原文，也按同一套规范编写或更新进展、需求、技术方案、测试和发布文档。

**[安装 Skill](#安装)** · [第一次使用](#第一次使用)

## 安装

### 用 Skills CLI 安装

在目标项目根目录运行，按提示选择宿主，并使用项目级安装。

```bash
npx skills add Ethereal-Space-one/agent-progress-wiki --skill agent-progress-wiki
```

私有仓库需要已有读取权限和 Git 认证。CLI 默认跟随主分支，可在仓库名后加 `@v0.1.0` 固定首版。[Skills CLI 安装文档](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#private-repositories)

### 手动安装 ZIP

从 [Releases](https://github.com/Ethereal-Space-one/agent-progress-wiki/releases/latest) 下载对应版本的 `agent-progress-wiki-v<版本号>.zip`。解压后，将整个 `agent-progress-wiki/` 放入对应工具的技能目录，再在目标项目打开新会话。

| 工具 | 用户级技能目录 | 调用 |
| --- | --- | --- |
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `~/.agents/skills/` | `$agent-progress-wiki` |
| [Claude Code 本地会话](https://code.claude.com/docs/en/skills#choose-where-skills-load) | `~/.claude/skills/` | `/agent-progress-wiki` |
| [DeepSeek Harness](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/skills) | `~/.dsh/skills/` 或 `DSH_HOME` 下的 `skills/` | `/agent-progress-wiki` |

## 第一次使用

**只读试跑**

> 使用 agent-progress-wiki，只查看当前项目的文档。指出一处难读的内容、一处目录问题和相应的整理建议。

预期得到带文件路径的建议，工作区保持只读。

**整理已有资料**

> 使用 agent-progress-wiki 整理项目文件，把散落资料按用途归位，并重排难读的说明。核对移动后受影响的引用。

**更新项目记录**

> 使用 agent-progress-wiki，把这次 v1.2 测试结果补进已有测试记录，保留上一轮证据，并链接本次核验回执。

## 规范与版本

- [技能入口](skills/agent-progress-wiki/SKILL.md) 定义存量整理与产出规范两条工作流。
- [项目文档通用规范](skills/agent-progress-wiki/references/wiki-format.md) 约定目录、命名、格式和证据，并附项目接入方式。
- [常用文档结构](skills/agent-progress-wiki/references/document-patterns.md) 给出进展、方案、测试、发布和需求的建议章节。
