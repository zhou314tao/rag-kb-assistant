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
MAX_LEN = 150

def split_long(text):
    if len(text) <= MAX_LEN:
        return [text]
    sentences = text.replace("。", "。\n").replace("？", "？\n").replace("！", "！\n").splitlines()
    blocks, cur = [], ""
    for s in sentences:
        if len(cur) + len(s) <= MAX_LEN:
            cur += s
        else:
            if cur:
                blocks.append(cur)
            cur = s
    if cur:
        blocks.append(cur)
    return blocks

def load_chunks():
    chunks = []
    for path in sorted(KB_DIR.glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        for para in text.split("\n\n"):
            para = para.strip()
            if not para:
                continue
            merged = []
            for line in para.splitlines():
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if line.startswith("-") and merged:
                    merged[-1] += " " + line
                else:
                    merged.append(line)
            for line in merged:
                for block in split_long(line):
                    chunks.append((path.name, block))
    return chunks

chunks = load_chunks()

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
