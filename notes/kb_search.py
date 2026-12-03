# 从真实文档读取并切块
from pathlib import Path

KB_DIR = Path("data/kb")

chunks = []
for path in sorted(KB_DIR.glob("*.txt")):
    text = path.read_text(encoding="utf-8")
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        chunks.append((path.name, line))

print("文档数:", len(list(KB_DIR.glob("*.txt"))))
print("切块数:", len(chunks))
for name, chunk in chunks[:5]:
    print(f"[{name}] {chunk[:30]}...")

from fastembed import TextEmbedding
import numpy as np

model = TextEmbedding(model_name="BAAI/bge-small-zh-v1.5")
chunk_vectors = list(model.embed([c[1] for c in chunks]))

def cosine(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

query = "Embedding 是怎么把文字变成向量的？"
qv = list(model.embed([query]))[0]
scores = [cosine(qv, v) for v in chunk_vectors]

top3 = sorted(zip(scores, chunks), key=lambda x: x[0], reverse=True)[:3]
for score, (name, text) in top3:
    print(round(score, 3), name, text[:30])
