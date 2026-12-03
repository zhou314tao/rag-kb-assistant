# 最小检索：问题 → 找出最相关的句子
from fastembed import TextEmbedding
import numpy as np

model = TextEmbedding(model_name="BAAI/bge-small-zh-v1.5")

docs = [
    "猫是一种宠物，喜欢晒太阳和吃鱼",
    "狗是人类好朋友，喜欢摇尾巴",
    "汽车是交通工具，用汽油或电力驱动",
]
query = "哪种动物爱吃鱼？"

doc_vectors = list(model.embed(docs))
query_vector = list(model.embed([query]))[0]

def cosine(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

for i, v in enumerate(doc_vectors):
    print(round(cosine(query_vector, v), 3), docs[i])
