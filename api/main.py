from fastapi import FastAPI
from pydantic import BaseModel
from fastembed import TextEmbedding
from pathlib import Path
import numpy as np

from api.prompts import build_answer_prompt
from api.llm import ask_llm

app = FastAPI()

# 启动时：读文档 → 切块 → 建向量索引（只做一次）
KB_DIR = Path("data/kb")
chunks = []
for path in sorted(KB_DIR.glob("*.txt")):
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            chunks.append((path.name, line))

model = TextEmbedding(model_name="BAAI/bge-small-zh-v1.5")
chunk_vectors = list(model.embed([c[1] for c in chunks]))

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

    # 2) 阈值判断
    if top[0][0] < 0.35:
        return {"question": req.question, "answer": "知识库中没有相关内容", "sources": []}

    # 3) 用 prompt 模板拼消息，交给封装好的 llm 调用
    context = "\n".join(f"[{name}] {text}" for score, (name, text) in top)
    system, user = build_answer_prompt(req.question, context)
    answer = ask_llm(system, user)

    return {
        "question": req.question,
        "answer": answer,
        "sources": [name for score, (name, text) in top],
    }
