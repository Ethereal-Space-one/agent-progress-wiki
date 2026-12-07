# 产物清单与机器索引

登记本项目中需要交付、复用或追溯的 Agent 产物。按任务组织资料，保留所在项目、正式版本和原件位置。一组共同交付的文件可用一个产物 ID 记录。

## 产物放在哪里

| 类型 | 常见产物 | 放置方式 |
| --- | --- | --- |
| 文档与决策 | 需求、研究、设计、技术方案、进展和纪要 | 更新现有文档原文，从项目文档链接。 |
| 代码与自动化 | 代码、配置、SQL、脚本、提示词、Skill 和工作流 | 在对应模块、仓库或宿主的工程路径维护。清单可链接原件、提交或版本。 |
| 数据与成品 | 表格、数据集、Notebook、PDF、幻灯片、网页、媒体和安装包 | 采用项目交付路径，保留原生格式。外部交付件可登记实际可访问的链接。 |
| 验证与运行记录 | 日志、截图、评测、测试报告、发布回执和运行证据 | 从附件与证据入口链接原件，标明对应版本、环境和核验范围。 |
| 工作接续 | 上一轮结论、待办、关键依赖和入口 | 更新进展页或接手说明，从产物记录链接相关出处。 |

## 人读产物清单

使用 `项目文档/产物清单.md` 或 `project-docs/artifact-catalog.md`。文件目录及释义说明文件的位置与作用，产物清单按任务说明交付结果和核验状态。完整 Wiki 从首页链接两页。

每条记录给出产物 ID、任务、类型、原件链接、状态和证据。按需记录版本或环境。下次更新同一产物时沿用 ID。独立交付的版本可用不同 ID 并链接版本历史。

| 产物 ID | 任务 | 产物 | 原件 | 状态与证据 |
| --- | --- | --- | --- | --- |
| `order-summary` | 订单报表 | 订单汇总表 | `exports/order-summary.xlsx` | 已生成。核对范围与结果见对应验收记录。 |

真实清单使用实际存在的链接。页面及机器索引引用同一组 ID 和证据，实际状态以执行、交付或发布原始记录为依据。

## 机器索引

新 Wiki 默认用 JSON 保存入口、任务路由和产物记录，已有格式可兼容扩展。`path_base` 相对索引所在目录。文件夹位于项目根目录下一层时，基准为 `..`。`path` 相对基准路径，外部产物用 `url`。人读页用可点击的 Markdown 链接指向同一目标。

| 字段 | 内容 |
| --- | --- |
| `schema_version` | 索引结构版本。以下示例采用 `1`。 |
| `project` | 项目 ID 及 `language`，记录初始化时选择的语言。 |
| `entrypoints` | 人读首页、目录、接手入口和产物清单对应的文档 ID。 |
| `documents` | 按文档 ID 保存的路径，可包含证据条目。 |
| `routes` | 按任务保存的文档 ID 列表，阅读顺序按数组排列。 |
| `artifacts` | 按产物 ID 保存的类型、任务、位置、进度状态和证据。 |

例子以中文路径展示。英文项目采用对应的英文路径和 `language: en`，字段和 ID 的格式相同。

```json
{
  "schema_version": 1,
  "path_base": "..",
  "project": { "id": "orders", "language": "zh-CN" },
  "entrypoints": {
    "human": "home",
    "directory": "directory",
    "agent": "handoff",
    "artifacts": "artifact-catalog"
  },
  "documents": {
    "home": { "path": "README for human.md" },
    "directory": { "path": "文件目录及释义.md" },
    "handoff": { "path": "机器接手/接手说明.md" },
    "artifact-catalog": { "path": "项目文档/产物清单.md" },
    "order-report-check": { "path": "附件与证据/订单报表验收.md" }
  },
  "routes": {
    "review-order-report": ["artifact-catalog", "order-report-check"]
  },
  "artifacts": {
    "order-summary": {
      "title": "订单汇总表",
      "kind": "spreadsheet",
      "task": "order-report",
      "path": "exports/order-summary.xlsx",
      "status": "produced",
      "evidence": ["order-report-check"]
    }
  }
}
```

按实际进度选择状态，例如 `draft`、`produced`、`delivered` 或 `archived`。核验结论写在证据或对应记录里。链接到一份报告表示可查证，具体测试通过项、环境和范围从报告读取。有相应执行依据时再登记已交付或已发布。

新增、移动或替换产物时，同时核对清单、机器索引、当前进展和证据。使用实际路径，校验所有入口、任务路由及证据 ID。需持续跟踪的失败记录和调查日志可作为证据保留。
