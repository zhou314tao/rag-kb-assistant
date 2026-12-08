# Streamlit 界面：RAG 知识库问答
import streamlit as st
from pathlib import Path
import numpy as np
from fastembed import TextEmbedding
from api.prompts import build_answer_prompt
from api.llm import ask_llm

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
    for path in sorted(Path("data/kb").glob("*.txt")):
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

@st.cache_resource  # 模型只加载一次
def load_kb():
    chunks = load_chunks()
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
