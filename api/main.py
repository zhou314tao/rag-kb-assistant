from fastapi import FastAPI
from pydantic import BaseModel
from fastembed import TextEmbedding
from pathlib import Path
import os
import httpx
import numpy as np
from openai import OpenAI

app = FastAPI()

# 启动时：读文档 → 切块 → 建向量索引 → 准备 DeepSeek 客户端（各做一次）
KB_DIR = Path("data/kb")
chunks = []
for path in sorted(KB_DIR.glob("*.txt")):
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            chunks.append((path.name, line))

model = TextEmbedding(model_name="BAAI/bge-small-zh-v1.5")
chunk_vectors = list(model.embed([c[1] for c in chunks]))

ds_client = OpenAI(
    api_key=os.environ["DEEPSEEK_API_KEY"],
    base_url="https://api.deepseek.com",
    http_client=httpx.Client(headers={"Accept-Encoding": "identity"}),
)

def cosine(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

class AskRequest(BaseModel):
    question: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/ask")
def ask(req: AskRequest):
    # 1) 检索：找最相关的 3 块
    qv = list(model.embed([req.question]))[0]
    scores = [cosine(qv, v) for v in chunk_vectors]
    top = sorted(zip(scores, chunks), key=lambda x: x[0], reverse=True)[:3]

    # 2) 阈值判断：分数太低就承认知识库里没有
    if top[0][0] < 0.35:
        return {"question": req.question, "answer": "知识库中没有相关内容", "sources": []}

    # 3) 拼 prompt：把检索到的资料 + 问题发给 DeepSeek
    context = "\n".join(f"[{name}] {text}" for score, (name, text) in top)
    prompt = f"请只根据下面的资料回答问题，不要编造资料里没有的内容。\n\n资料：\n{context}\n\n问题：{req.question}"

    resp = ds_client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": prompt}],
    )
    answer = resp.choices[0].message.content

    return {
        "question": req.question,
        "answer": answer,
        "sources": [name for score, (name, text) in top],
    }
