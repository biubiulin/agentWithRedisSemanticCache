import os
import base64
from typing import List, Optional
from .config import (
    TUZI_API_KEY,
    TUZI_BASE_URL,
    MOONSHOT_API_KEY,
    MOONSHOT_BASE_URL,
    MOONSHOT_MODEL,
)

SYS_PROMPT = (
    "You are a helpful assistant. Use the provided context to answer the question. "
    "If the answer is not in the context, say you don't know."
)


def format_context(snippets: List[str]) -> str:
    numbered = [f"[{i + 1}] {s}" for i, s in enumerate(snippets)]
    return "\n".join(numbered)


def call_llm_openai(prompt: str) -> str:
    try:
        from openai import OpenAI

        client = OpenAI(api_key=TUZI_API_KEY, base_url=TUZI_BASE_URL)
        resp = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": SYS_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            max_tokens=512,
        )
        return resp.choices[0].message.content.strip()
    except Exception:
        return ""


def answer_with_fallback(question: str, snippets: List[str]) -> str:
    context = format_context(snippets)
    prompt = (
        f"Context:\n{context}\n\nQuestion: {question}\nAnswer concisely in Chinese."
    )
    if TUZI_API_KEY or os.getenv("TUZI_API_KEY"):
        ans = call_llm_openai(prompt)
        if ans:
            return ans
    # fallback: simple extractive answer
    if not snippets:
        return "我不知道。"
    # Return the most relevant snippet as a concise summary proxy
    return snippets[0][:1000]


def analyze_file_with_moonshot(
    file_path: str, prompt: str = "请详细描述这个文件的内容"
) -> str:
    """
    使用Moonshot API (Kimi k2.5) 分析图片或PDF内容

    支持格式:
    - 图片: jpg, jpeg, png, gif, webp
    - 文档: pdf (通过file-extract提取文本层)

    Args:
        file_path: 文件路径
        prompt: 用户输入的提示词

    Returns:
        模型返回的分析结果
    """
    try:
        from openai import OpenAI

        # 创建Moonshot客户端
        client = OpenAI(
            api_key=MOONSHOT_API_KEY or os.getenv("MOONSHOT_API_KEY"),
            base_url=MOONSHOT_BASE_URL,
        )

        # 确定文件类型
        ext = os.path.splitext(file_path)[1].lower()

        # PDF文件：使用Files API上传后引用
        if ext == ".pdf":
            with open(file_path, "rb") as f:
                file_object = client.files.create(file=f, purpose="file-extract")

            file_content = client.files.content(file_id=file_object.id).text

            messages = [
                {
                    "role": "system",
                    "content": "你是Kimi，一个擅长处理PDF文件的AI助手。请结合文件内容回答用户问题。",
                },
                {
                    "role": "user",
                    "content": f"文件内容：\n{file_content}\n\n用户问题：{prompt}",
                },
            ]
        else:
            # 图片文件：base64编码传输
            with open(file_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode("utf-8")

            mime_type = {
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".png": "image/png",
                ".gif": "image/gif",
                ".webp": "image/webp",
            }.get(ext, "image/jpeg")

            messages = [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{mime_type};base64,{image_data}"
                            },
                        },
                        {"type": "text", "text": prompt},
                    ],
                }
            ]

        # 调用API
        response = client.chat.completions.create(
            model=MOONSHOT_MODEL, messages=messages, temperature=1, max_tokens=2048
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        return f"文件分析失败: {str(e)}"
