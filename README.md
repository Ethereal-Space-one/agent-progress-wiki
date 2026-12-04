# 项目进展 Wiki

`project-progress-wiki` 是面向 Codex、Claude Code 和 DeepSeek Harness 的 Agent Skill。它在选定的项目目录里整理已有资料，也指导 Agent 编写或更新后续项目文档。

- **整理存量。** 按用途归类文件，按需改名，直接重排原文，并修复受影响的文件引用。
- **规范产出。** 写作前确定文档类型、版本和落点，优先更新已有记录，按需要补充依据和相关链接。

## 安装

克隆仓库或下载 ZIP，保留 [技能目录](skills/project-progress-wiki/) 的完整结构。将该目录复制到所用工具的个人技能目录。也可以在目标位置创建指向该技能目录的符号链接，便于跟随仓库更新。

| 工具 | 个人技能目录中的目标位置 | 调用方式 |
| --- | --- | --- |
| Codex | `~/.agents/skills/project-progress-wiki/` | `$project-progress-wiki` |
| Claude Code 本地会话 | `~/.claude/skills/project-progress-wiki/` | `/project-progress-wiki` |
| DeepSeek Harness | `~/.dsh/skills/project-progress-wiki/` | `/project-progress-wiki` |

平台文档见 [Codex Skills](https://learn.chatgpt.com/docs/build-skills)、[Claude Code Skills](https://code.claude.com/docs/en/skills#choose-where-skills-load) 和 [DeepSeek Harness Skills](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/skills#本地发现优先级)。

## 使用

在项目工作目录里调用技能，并说明本次任务。以下请求可接在表中的调用名后。

- 整理现有项目文档，把散落资料归位并改善正文排版。
- 把本次测试结果补到 v1.2 的已有测试记录，链接核验原件。
- 只查看现有目录，给出整理方案。

希望项目后续任务持续应用这套规范时，可在项目指令中添加相应规则。[项目接入方式](skills/project-progress-wiki/references/wiki-format.md#项目接入)

## 技能内容

- [SKILL.md](skills/project-progress-wiki/SKILL.md) 定义整理和编写两条工作流。
- [通用规范](skills/project-progress-wiki/references/wiki-format.md) 约定目录、命名、格式、证据和引用。
- [常用文档结构](skills/project-progress-wiki/references/document-patterns.md) 提供进展、方案、测试、发布和需求文档的参考章节。
