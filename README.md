# rag-kb-assistant

文本知识库问答助手（RAG）。读取 `data/kb/` 下的文本，用本地 BGE 模型做语义检索，再调用 DeepSeek 基于检索结果生成答案，并返回引用来源。提供 FastAPI 接口和 Streamlit 网页界面两种入口。

## 已实现

- [x] 文档读取与切块：段落级合并，最多 150 字一块，列表项并入所属段落
- [x] 本地向量化：`fastembed` + `BAAI/bge-small-zh-v1.5`（512 维，不需要 API key）
- [x] 语义检索：余弦相似度，返回 Top3
- [x] 阈值保护：最高分低于 0.35 时返回"知识库中没有相关内容"
- [x] 生成：DeepSeek `deepseek-chat`，SYSTEM/USER 双层 prompt 限定"只根据资料回答"
- [x] 代码分层：prompt 模板、大模型调用、业务流程拆成三个模块；调用层含超时 20s + 重试 2 次 + 异常兜底
- [x] FastAPI 接口：`/health`、`/ask`
- [x] Streamlit 网页界面：输入问题、显示答案与引用来源，模型用 `@st.cache_resource` 只加载一次
- [x] 评测集：15 条问题（13 有答案 + 2 无答案），检索命中率 100%，端到端拒答率 100%

未做：Chroma 向量库、PDF 解析、Agent。当前是最小可演示版本。

## 工作流程

问题 → 本地 BGE 向量化 → 与知识库各块算余弦相似度 → 取 Top3 → 拼 prompt → DeepSeek 生成 → 返回 answer 与 sources

检索只负责粗略圈定范围，大模型负责从 Top3 中挑出真正相关的内容。实测中"RAG 是什么？"这个问题，检索第一名是 embedding.txt（0.553），rag.txt 只排第三（0.53），但生成阶段准确选用了 rag.txt 的内容。

### 两道防线：为什么单一阈值不够

系统对"知识库里没有答案"的问题有两层防护：

1. **检索层阈值**：最高分低于 0.35 直接拒答。能拦住"成都今天天气"这类完全无关的问题（得分 0.323）。
2. **生成层 prompt 约束**：对"Git 有哪些分支管理命令"这类问题，文档里有 Git/commit/push 等词，检索得分高达 0.546，阈值拦不住；但资料里实际没有分支命令，DeepSeek 依据 prompt 约束正确返回"资料中没有相关信息"。

关键实测：该问题（0.546）与"怎么让模型别瞎编乱造"（0.563，有答案）只差 0.017——任何能拦住前者的阈值都会误杀后者。这证明"相关但无答案"无法靠调阈值解决，必须靠生成层的语义判断兜底。

### 一次未采纳的优化：Rerank

尝试用 `BAAI/bge-reranker-base` 对检索 Top10 做二次排序（`notes/rerank_compare.py`、`eval/rerank_eval.py`）。结果：Top3 命中率仍为 13/13、拒答仍为 1/2，与未重排时持平。虽然"RAG 是什么？"这一条上重排把 rag.txt 从第三提到第一，但生成层本就从 Top3 中判断，Top1 顺序不影响最终答案；且该模型体积 1.04 GB，收益不足以抵消依赖成本，故未接入主链路。保留评测脚本作为决策依据。

### 切块策略改进（两次验证）

旧策略逐行切块得到 20 块，最长 151 字、最短 20 字。改为段落级合并、列表项并入所属段落、单块上限 150 字后为 19 块，最长 134 字、最短 23 字，分布更均匀。

但重跑 15 条评测后命中率仍为 13/13、拒答仍为 1/2，**与旧版持平**——如实记录为"块长分布改善，检索指标未变"，不宣称效果提升。另外"Git 有哪些分支管理命令"的相似度从 0.546 变为 0.547，仍然漏过 0.35 阈值，第二次验证"相关但无答案"的问题无法靠切块或调阈值解决，只能靠生成层 prompt 兜底。

## 目录结构

- `app.py` — Streamlit 网页界面入口
- `api/main.py` — FastAPI 服务，启动时读取知识库并建索引，只做一次
- `api/prompts.py` — prompt 模板：SYSTEM 放规则，USER 放资料与问题
- `api/llm.py` — 大模型调用封装：超时、重试、异常处理
- `data/kb/` — 3 篇知识库文档（rag / embedding / git）
- `eval/` — 评测集与脚本：`testset.py`（15 条用例）、`run_eval.py`（检索命中率）、`test_generation.py`（端到端拒答验证）、`rerank_eval.py`（重排序对比实验）
- `notes/` — 学习过程脚本：词频向量、真实 Embedding、检索、生成测试、Rerank 对比
- `scripts/` — 批量重命名、关键词提取、HTTP 探测
- `sql/` — SQLite 练习（JOIN、GROUP BY）
- `data/sample/` — 早期占位样本，非知识库

三种入口（网页、API、评测）复用同一套 `prompts.py` 与 `llm.py` 模块；切块策略一致（段落级合并 + 150 字上限）。注意切块逻辑目前在这三个文件各写一份，修改时必须同步三处。

## 本地运行

1. 建环境：`python -m venv .venv`，激活 `source .venv/Scripts/activate`
2. 装依赖：`python -m pip install -r requirements.txt`
3. 设置 key：`export DEEPSEEK_API_KEY="你的key"`（仅当前终端有效，切勿提交到仓库）

### 启动网页界面（推荐演示用）

```bash
python -m streamlit run app.py
```

浏览器打开 `http://localhost:8501`，输入问题即可看到答案与引用来源。首次启动会问是否接收邮件，留空回车跳过。

### 启动 API 服务

```bash
python -m uvicorn api.main:app --reload
```

访问 `http://127.0.0.1:8000/health` 应显示 `{"status":"ok"}`。测试 `/ask`：另开一个终端运行 `python notes/test_ask.py`。

首次运行会下载约 95 MB 的 BGE 模型。国内网络若下载卡住，在启动命令前加两个环境变量：

```bash
HF_ENDPOINT=https://hf-mirror.com HF_HUB_DISABLE_XET=1 python -m streamlit run app.py
```

## 运行评测

```bash
python eval/run_eval.py                          # 检索命中率，不需要 key
export DEEPSEEK_API_KEY="你的key"                # 端到端测试需要 key
PYTHONPATH=. python eval/test_generation.py      # 从项目根目录运行
```

`PYTHONPATH=.` 用于把项目根目录加入 Python 搜索路径，否则脚本找不到 `api` 包。

## 安全说明

API key 通过环境变量读取（`os.environ`），代码中不含任何密钥；`.gitignore` 已排除 `.venv/`、`__pycache__/`、`*.pyc`、`data/*.db`。
