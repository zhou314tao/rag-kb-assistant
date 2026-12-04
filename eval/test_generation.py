# 端到端验证：检索层没拦住的问题，生成层能不能拦住
from pathlib import Path
import numpy as np
from fastembed import TextEmbedding
from api.prompts import build_answer_prompt
from api.llm import ask_llm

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

question = "Git 有哪些常用的分支管理命令？"
qv = list(model.embed([question]))[0]
scores = [cosine(qv, v) for v in chunk_vectors]
top = sorted(zip(scores, chunks), key=lambda x: x[0], reverse=True)[:3]
context = "\n".join(f"[{name}] {text}" for score, (name, text) in top)
system, user = build_answer_prompt(question, context)
answer = ask_llm(system, user)

print("问题:", question)
print("资料:", context[:100], "...")
print("答案:", answer)
