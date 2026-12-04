# Prompt 模板：把"怎么问"从业务代码里抽出来

def build_answer_prompt(question: str, context: str) -> tuple[str, str]:
    system = (
        "你是一个知识库问答助手。"
        "只能根据提供的资料回答问题。"
        "如果资料里没有答案，就明确说资料中没有相关信息，不要编造。"
    )
    user = f"""资料：
{context}

问题：{question}

请依据上面的资料作答。"""
    return system, user

if __name__ == "__main__":
    s, u = build_answer_prompt("RAG 是什么？", "[rag.txt] RAG 是检索增强生成")
    print("=== SYSTEM ===")
    print(s)
    print("=== USER ===")
    print(u)
