# DeepSeek Harness Web 插件

这层插件只注册仓库自带的 `agent-progress-wiki` Skill。不会将文件复制到用户或项目技能目录，也不增加后台任务、外部账号或网络请求。Skill 正文与 v0.2.0 相同。

## 从构建包安装

在发布包所在的目录运行：

```sh
dsh plugin --profile web add ./agent-progress-wiki-dsh-0.2.1.tgz
```

重启 Web profile，打开一个新会话，在输入框选 `/agent-progress-wiki`。首次可要求只读盘点 README 和文档目录，看到建议后停住，不移动或改写文件。若已安装同名的项目级或用户级 Skill，请先核对实际加载来源，插件不会覆盖或删除已有副本。

卸载：`dsh plugin --profile web remove agent-progress-wiki-dsh`，重启 Web profile。卸载只移除插件提供的副本。Web profile 验收不代表原生 Desktop 兼容。

## 维护者打包

从固定提交执行 `npm pack --ignore-scripts`。核对归档中包含 MIT 许可、清单、补丁、入口以及原始 Skill，确认没有用户资料或安装脚本。
