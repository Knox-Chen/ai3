# 本地部署：本周 AI 科研新进展（一键查看）

这是一个可本地运行的网页应用：启动后自动抓取 **arXiv 最近 7 天**发布的 AI 相关论文，生成本周汇总，并在页面中附上原文链接（arXiv/ PDF）。

## 功能

- 一键查看：打开网页即可看到本周新论文列表与“本周汇总”
- 自动抓取：默认抓取最近 7 天的 arXiv 论文（可选分类、数量）
- 本地缓存：抓取结果保存到 `data/cache.json`，避免每次刷新都打 arXiv
- 全黑科研风 UI：适合夜间阅读

## 运行（Windows / PowerShell）

1) 创建虚拟环境并安装依赖：

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2) 启动服务：

```bash
python -m uvicorn app.main:app --reload --port 8000
```

3) 打开浏览器：

- `http://127.0.0.1:8000`

## 使用说明

页面顶部可以调整：

- `分类（categories）`：默认 `cs.AI,cs.LG,stat.ML`
- `论文数量（max_results）`：默认 50
- `强制刷新（force_refresh）`：忽略缓存重新抓取

## 数据来源与限制

- 论文数据来自 arXiv Atom/RSS（公开接口）。
- “本周汇总”是基于标题与摘要的轻量文本汇总（非大模型推理）。如果你希望用本地大模型做更高质量的总结，可以在此基础上接入你机器上的 LLM（我可以继续帮你加）。

