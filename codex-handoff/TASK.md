# Codex → Muse 连通性测试

- task_id: ping-20261212-7e41
- type: ping
- status: ready
- budget: 0

只测试仓库读取和回写。禁止生成视频、消耗积分、上传素材或修改其他文件。
请 Muse 在 main 分支的 codex-handoff/output/ping-20261212-7e41.json 写入以下回执，将 source_commit 填为读取时的完整 Git 提交 SHA。若已有同编号回执则跳过。

```json
{"task_id":"ping-20261212-7e41","status":"ack","source_commit":"<SHA>","worker":"Muse"}
```
