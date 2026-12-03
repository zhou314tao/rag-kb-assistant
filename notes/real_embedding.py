# 真实中文 Embedding：看语义相似度
import numpy as np
from fastembed import TextEmbedding

model = TextEmbedding(model_name="BAAI/bge-small-zh-v1.5")

words = ["猫", "狗", "汽车"]
vectors = list(model.embed(words))

print("向量长度:", len(vectors[0]))

def cosine(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

print("猫 vs 狗:", round(cosine(vectors[0], vectors[1]), 3))
print("猫 vs 汽车:", round(cosine(vectors[0], vectors[2]), 3))
