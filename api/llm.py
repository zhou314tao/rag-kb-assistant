# 大模型调用的统一封装：超时 + 重试 + 异常处理
import os
import time
import httpx
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DEEPSEEK_API_KEY"],
    base_url="https://api.deepseek.com",
    http_client=httpx.Client(headers={"Accept-Encoding": "identity"}),
)

def ask_llm(system: str, user: str, retries: int = 2) -> str:
    """调用 DeepSeek，失败时最多重试 retries 次。"""
    for i in range(retries + 1):
        try:
            resp = client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                timeout=20,
            )
            return resp.choices[0].message.content
        except Exception as e:
            if i == retries:
                return f"[调用失败] {type(e).__name__}: {e}"
            time.sleep(1)
