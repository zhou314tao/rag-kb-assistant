from pathlib import Path
import numpy as np
from fastembed import TextEmbedding

RESUME_DIR = Path("data/resumes")

resumes = []
for path in sorted(RESUME_DIR.glob("*.txt")):
    text = path.read_text(encoding="utf-8").strip()
    resumes.append((path.name, text))

print("简历份数:", len(resumes))

model = TextEmbedding(model_name="BAAI/bge-small-zh-v1.5")
vectors = list(model.embed([text for name, text in resumes]))

def cosine(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

question = "谁有 Python 和 RAG 经验？"
qv = list(model.embed([question]))[0]

scored = []
for (name, text), vec in zip(resumes, vectors):
    scored.append((cosine(qv, vec), name))

scored.sort(reverse=True)
for score, name in scored:
    print(round(score, 3), name)
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from api.llm import ask_llm

context = "\n\n".join(f"[{name}]\n{text}" for name, text in resumes)

system = "你是招聘筛选助手。只根据简历原文判断，不要编造。明确回答谁符合、谁不符合及理由。"
user = f"""以下是三份简历：

{context}

问题：谁有 Python 和 RAG 的实际项目经验？

请逐一判断每位候选人是否符合，并说明理由。只依据简历原文。"""

answer = ask_llm(system, user)
print("\n=== 大模型判断 ===")
print(answer)
