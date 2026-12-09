# Agent Progress Wiki

拿到一份报告，怎么找到生成它的脚本，知道测的是哪一版？Agent Progress Wiki 用 Markdown 把文档、产物和验证证据连起来。人从首页找原件，下一位 Agent 从索引找到同一份交付物。已有项目可以只登记一项产物，不必先重排整个目录。

## 安装

在目标项目根目录运行，按提示选择宿主和安装范围：

```sh
npx skills add Ethereal-Space-one/agent-progress-wiki --skill agent-progress-wiki
```

这条命令跟随仓库默认分支。要固定版本，可选下方的 [Release ZIP 或 DSH 插件](#兼容性与边界)。

## 第一次使用

在有 README、报告或测试记录的项目里，新开会话，发这一句：

> 使用 agent-progress-wiki，只读盘点当前项目。挑一份已有产物，告诉我从哪份文档能找到它、哪条记录能证明这一版测过；缺少证据就标待核。先不建 Wiki，也不移动或改写文件。

**预期结果：** 给出一条能沿着读下去的路径：“入口文档 → 产物 → 对应版本的证据”。没有入口或证据就明确缺哪一项，不把“文件存在”写成“验证通过”。只读盘点在回复里结束。

## 目录结构

需要长期维护时，再指定整理范围和语言。完整 Wiki 保留以下入口；如果只登记一份新报告，沿用项目现有清单，链接报告和证据原件即可。

| 去哪里找 | 简体中文 Wiki | English wiki |
| --- | --- | --- |
| 从这里开始读 | `README for human.md` | `README for human.md` |
| 目录和文件说明 | `文件目录及释义.md` | `file-directory-for-human.md` |
| 进展、方案与产物清单 | `项目文档/` | `project-docs/` |
| Agent 接手说明与机器索引 | `机器接手/` | `agent-handoff/` |
| 附件与验证原件入口 | `附件与证据/` | `attachments-and-evidence/` |

依赖固定位置的工程文件保留原处，用相对链接指向它们。实际迁移前先核对引用关系，迁移后再检查链接与附件。

## 兼容性与边界

### 手动安装 ZIP

从 [v0.2.1 Release](https://github.com/Ethereal-Space-one/agent-progress-wiki/releases/tag/v0.2.1) 下载 `agent-progress-wiki-v0.2.1.zip`。把解压后的整个 `agent-progress-wiki/` 放入技能目录，保留 `agents/` 和 `references/`，再开新会话：

| 宿主 | 用户级技能目录 | 调用 |
| --- | --- | --- |
| Codex | `~/.agents/skills/` | `$agent-progress-wiki` |
| Claude Code | `~/.claude/skills/` | `/agent-progress-wiki` |
| DeepSeek Harness | `${DSH_HOME:-$HOME/.dsh}/skills/` | `/agent-progress-wiki` |

**DSH Web 插件：** 下载同一 Release 的 `agent-progress-wiki-dsh-0.2.1.tgz`，在下载目录运行 `dsh plugin --profile web add ./agent-progress-wiki-dsh-0.2.1.tgz`，重启 Web profile。也可用固定包名 `dsh plugin --profile web add agent-progress-wiki-dsh@0.2.1`。[安装和卸载说明](dsh/README.md)

v0.2.1 在隔离的 Linux DSH Web profile 核对了安装、原生目录读取正文、卸载与复装；未验收原生 Desktop 或模型调用。Wiki 本身是普通文件，不需要常驻服务。

## 规范

[Skill 正文](skills/agent-progress-wiki/SKILL.md) · [中英文目录规范](skills/agent-progress-wiki/references/wiki-format.md) · [产物清单与机器索引](skills/agent-progress-wiki/references/artifact-catalog.md) · [常用文档结构](skills/agent-progress-wiki/references/document-patterns.md) · [MIT 许可证](LICENSE)

This project authorizes [DSH Plugin](https://dsh-plugin.org/) to list this repository and display its plugin information.
