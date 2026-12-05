# Rerank 前后对比：验证能否把 rag.txt 排到第一
from pathlib import Path
import numpy as np
from fastembed import TextEmbedding
from fastembed.rerank.cross_encoder import TextCrossEncoder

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

question = "RAG 是什么？"
qv = list(model.embed([question]))[0]
scores = [cosine(qv, v) for v in chunk_vectors]
top5 = sorted(zip(scores, chunks), key=lambda x: x[0], reverse=True)[:5]

print("=== 重排序前（向量 Top5）===")
for score, (name, text) in top5:
    print(round(score, 3), name, text[:25])

# 用交叉编码器对这 5 块重新打分
reranker = TextCrossEncoder(model_name="BAAI/bge-reranker-base")
docs = [text for score, (name, text) in top5]
new_scores = list(reranker.rerank(question, docs))

ranked = sorted(zip(new_scores, top5), key=lambda x: x[0], reverse=True)
print("\n=== 重排序后 ===")
for new_score, (old_score, (name, text)) in ranked:
    print(round(new_score, 3), name, text[:25])
