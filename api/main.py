from fastapi import FastAPI
from pydantic import BaseModel
from fastembed import TextEmbedding
import numpy as np

app = FastAPI()

# 服务启动时加载一次，不要放到 ask() 里面
model = TextEmbedding(model_name="BAAI/bge-small-zh-v1.5")
docs = [
    "猫是一种宠物，喜欢晒太阳和吃鱼",
    "狗是人类好朋友，喜欢摇尾巴",
    "汽车是交通工具，用汽油或电力驱动",
]
doc_vectors = list(model.embed(docs))

def cosine(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

class AskRequest(BaseModel):
    question: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/ask")
def ask(req: AskRequest):
    qv = list(model.embed([req.question]))[0]
    scores = [cosine(qv, v) for v in doc_vectors]
    best = int(np.argmax(scores))
    return {
        "question": req.question,
        "answer": docs[best],
        "score": round(scores[best], 3),
    }
