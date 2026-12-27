# 换一个会话，能接上刚改过的决定吗？

[English](continuity.md) · [安装指南](../docs/zh-CN/quick-start.md) · [工具定义](../mcp/schemas/tools.json)

报表导入端原先接收 CSV，现在要求每行一个 JSON 对象。编码仍然用 UTF-8。新会话需要找回这两项要求，也要知道**含换行符的字段还没有验证**。

请在临时记忆库和练习项目中操作。以下是 MCP 工具的参数示例，请先查看宿主实际提供的工具。将租户、工作区、仓库和分支换成已授权的实际值。宿主已注入范围时沿用宿主设置。手动填写范围不会授予访问权。

## 会话一 · 更新决定

1. 调用 `memory_memorize`，记下本次新建记录的 ID。写入失败或无法唯一确认目标时先停止。

```json
{
  "content": "Export reports as CSV using UTF-8.",
  "source": "quickstart",
  "context": { "tenant_id": "demo-tenant", "workspace": "demo", "repository": "reports", "branch": "feature/export" }
}
```

2. 用户确认改格式后，调用 `memory_correct`。将 `RECORD_ID` 换成上一步的 ID。替换文本中保留 UTF-8，避免漏掉仍有效的约束。

```json
{
  "target_atom": "RECORD_ID",
  "action": "replace",
  "reason": "The importer now reads one JSON object per line.",
  "new_content": "Export reports as JSON Lines using UTF-8.",
  "context": { "tenant_id": "demo-tenant", "workspace": "demo", "repository": "reports", "branch": "feature/export" }
}
```

3. 检查纠正结果。确认成功后调用 `memory_handoff`，写明哪些工作尚未验证并保留回执。调用超时时先查已有记录，避免重复写入。

```json
{
  "summary": "Report export now requires JSON Lines and UTF-8. The importer expects one object per line. No code changes verified. Next, test a field containing a newline.",
  "context": { "tenant_id": "demo-tenant", "workspace": "demo", "repository": "reports", "branch": "feature/export" }
}
```

## 会话二 · 动手前先核实

在同一检出目录打开新会话，检查 `git branch --show-current` 和当前记忆库。通过 `memory_agent_brief` 获取进度。

```json
{
  "query": "What should the report exporter produce and what still needs testing?",
  "context": { "tenant_id": "demo-tenant", "workspace": "demo", "repository": "reports", "branch": "feature/export" }
}
```

用 `memory_recall` 查当前决定。如果宿主提供 `memory_history`，还可以用原记录 ID 查看变更历史。另行检查工作区文件。

| 验证项 | 预期结果 |
| --- | --- |
| 当前格式 | JSON Lines。历史中仍可出现 CSV。 |
| 保留的约束 | UTF-8。 |
| 待办事项 | 验证字符串中的换行不会把一条记录拆成两行。 |
| 分支对照 | 另开分支，限定仅当前分支且禁用共享时，不能把原分支的任务当成当前任务。 |

如果证据缺失、相互矛盾或范围不符，请先核实再修改。下一步可以写出两条记录，让第一条含换行符，确认文件只有两行，且解码后与输入一致。

[用 SDK 演练写入、纠正和召回](README.md) · [返回中文首页](../README.zh-CN.md)
