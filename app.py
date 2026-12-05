# Streamlit 界面：RAG 知识库问答
import streamlit as st
from pathlib import Path
import numpy as np
from fastembed import TextEmbedding
from api.prompts import build_answer_prompt
from api.llm import ask_llm

@st.cache_resource  # 模型只加载一次
def load_kb():
    chunks = []
    for path in sorted(Path("data/kb").glob("*.txt")):
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                chunks.append((path.name, line))
    model = TextEmbedding(model_name="BAAI/bge-small-zh-v1.5")
    return model, chunks, list(model.embed([c[1] for c in chunks]))

model, chunks, vectors = load_kb()

def cosine(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

st.title("RAG 知识库问答")
question = st.text_input("请输入问题")

if st.button("提问") and question:
    qv = list(model.embed([question]))[0]
    scores = [cosine(qv, v) for v in vectors]
    top = sorted(zip(scores, chunks), key=lambda x: x[0], reverse=True)[:3]

    if top[0][0] < 0.35:
        st.write("知识库中没有相关内容")
    else:
        context = "\n".join(f"[{name}] {text}" for score, (name, text) in top)
        system, user = build_answer_prompt(question, context)
        answer = ask_llm(system, user)
        sources = [name for score, (name, text) in top]
        st.write("**答案**：", answer)
        st.write("**来源**：", "、".join(sources))

