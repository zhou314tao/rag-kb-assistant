# rag-kb-assistant

文本知识库问答助手（RAG）。读取 `data/kb/` 下的文本，用本地 BGE 模型做语义检索，再调用 DeepSeek 基于检索结果生成答案，并返回引用来源。

## 已实现

- [x] 文档读取与切块：按行读取 `data/kb/*.txt`，跳过空行与标题行
- [x] 本地向量化：`fastembed` + `BAAI/bge-small-zh-v1.5`（512 维，不需要 API key）
- [x] 语义检索：余弦相似度，返回 Top3
- [x] 阈值保护：最高分低于 0.35 时返回"知识库中没有相关内容"，避免模型基于无关资料编造
- [x] 生成：DeepSeek `deepseek-chat`，prompt 限定"只根据资料回答"
- [x] FastAPI 接口：`/health`、`/ask`

未做：网页界面、Chroma 向量库、PDF 解析。当前是命令行 + API 的最小可演示版本。

## 工作流程

问题 → 本地 BGE 向量化 → 与知识库各块算余弦相似度 → 取 Top3 → 拼 prompt → DeepSeek 生成 → 返回 answer 与 sources

检索只负责粗略圈定范围，大模型负责从 Top3 中挑出真正相关的内容。实测中"RAG 是什么？"这个问题，检索第一名是 embedding.txt（0.553），rag.txt 只排第三（0.53），但生成阶段准确选用了 rag.txt 的内容。

## 目录结构

- `api/main.py` — FastAPI 服务，启动时读取知识库并建索引，只做一次
- `data/kb/` — 3 篇知识库文档（rag / embedding / git）
- `notes/` — 学习过程脚本：词频向量、真实 Embedding、检索、生成测试
- `scripts/` — 批量重命名、关键词提取、HTTP 探测
- `sql/` — SQLite 练习（JOIN、GROUP BY）
- `data/sample/` — 早期占位样本，非知识库

## 本地运行

1. 建环境：`python -m venv .venv`，激活 `source .venv/Scripts/activate`
2. 装依赖：`python -m pip install -r requirements.txt`
3. 设置 key：`export DEEPSEEK_API_KEY="你的key"`（仅当前终端有效，切勿提交到仓库）
4. 启动：`python -m uvicorn api.main:app --reload`
5. 验证：访问 `http://127.0.0.1:8000/health`，应显示 `{"status":"ok"}`

首次运行会下载约 95 MB 的 BGE 模型。国内网络若下载卡住，启动时加两个参数：

```bash
HF_ENDPOINT=https://hf-mirror.com HF_HUB_DISABLE_XET=1 python -m uvicorn api.main:app --reload
```

测试 `/ask`：另开一个终端运行 `python notes/test_ask.py`，会发 POST 请求并打印 JSON 结果。

## 安全说明

API key 通过环境变量读取（`os.environ`），代码中不含任何密钥；`.gitignore` 已排除 `.venv/`、`__pycache__/`、`*.pyc`、`data/*.db`。
