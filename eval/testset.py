# 评测集：每条 = 一个问题 + 期望命中的来源文件
# expected_source 为 None 表示知识库里没有答案，系统应该拒答
TESTSET = [
    {"question": "RAG 的运行过程分为哪两步？", "expected_source": "rag.txt"},
    {"question": "为什么 RAG 能让答案更准确、可追溯？", "expected_source": "rag.txt"},
    {"question": "检索质量对 RAG 系统为什么重要？", "expected_source": "rag.txt"},
    {"question": "Embedding 本质是什么技术？", "expected_source": "embedding.txt"},
    {"question": "为什么语义相近的文字向量也相近？", "expected_source": "embedding.txt"},
    {"question": "余弦相似度分数越接近 1 代表什么？", "expected_source": "embedding.txt"},
    {"question": "猫和狗的相似度实测是多少？", "expected_source": "embedding.txt"},
    {"question": "commit 和 push 分别是什么作用？", "expected_source": "git.txt"},
    {"question": "push 失败时你当时怎么处理的？", "expected_source": "git.txt"},
    {"question": "Git 怎么管理文件的改动历史？", "expected_source": "git.txt"},
    {"question": "成都今天天气怎么样？", "expected_source": None},
    {"question": "怎么让模型别瞎编乱造？", "expected_source": "rag.txt"},
    {"question": "Git 有哪些常用的分支管理命令？", "expected_source": None},
    {"question": "Embedding 在 RAG 里起什么作用？", "expected_source": "rag.txt"},
    {"question": "猫和汽车的相似度是多少？", "expected_source": "embedding.txt"},

]

print("评测用例数:", len(TESTSET))
print("第一条问题:", TESTSET[0]["question"])
print("第一条期望来源:", TESTSET[0]["expected_source"])
