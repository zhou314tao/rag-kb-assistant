# Rerank 全量评测：检索 Top10 → rerank → Top3，对比命中率
from pathlib import Path
import numpy as np
from fastembed import TextEmbedding
from fastembed.rerank.cross_encoder import TextCrossEncoder
from testset import TESTSET

KB_DIR = Path("data/kb")
chunks = []
for path in sorted(KB_DIR.glob("*.txt")):
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            chunks.append((path.name, line))

embed_model = TextEmbedding(model_name="BAAI/bge-small-zh-v1.5")
chunk_vectors = list(embed_model.embed([c[1] for c in chunks]))
reranker = TextCrossEncoder(model_name="BAAI/bge-reranker-base")

def cosine(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

hit = 0
reject_ok = 0
total_q = sum(1 for item in TESTSET if item["expected_source"] is not None)
total_none = len(TESTSET) - total_q

for item in TESTSET:
    q = item["question"]
    expected = item["expected_source"]
    qv = list(embed_model.embed([q]))[0]
    scores = [cosine(qv, v) for v in chunk_vectors]
    top10 = sorted(zip(scores, chunks), key=lambda x: x[0], reverse=True)[:10]

    docs = [text for score, (name, text) in top10]
    rscores = list(reranker.rerank(q, docs))
    ranked = sorted(zip(rscores, top10), key=lambda x: x[0], reverse=True)[:3]
    sources = [name for rs, (os, (name, text)) in ranked]

    if expected is None:
        ok = top10[0][0] < 0.35
        reject_ok += 1 if ok else 0
        print(f"{'PASS' if ok else 'FAIL'} 拒答[{top10[0][0]:.3f}] {q}")
    else:
        ok = expected in sources
        hit += 1 if ok else 0
        print(f"{'PASS' if ok else 'FAIL'} {q} -> {sources}")

print(f"\nRerank 后命中率: {hit}/{total_q} = {hit/total_q:.0%}")
print(f"拒答正确率: {reject_ok}/{total_none} = {reject_ok/total_none:.0%}")
print("对比 → 原检索: 命中 13/13 = 100%, 拒答 1/2 = 50%")
