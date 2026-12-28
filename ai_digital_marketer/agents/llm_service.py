
import os

from dotenv import load_dotenv
from google import genai
from agents.llm_client import LLMClient

load_dotenv()

client = LLMClient()


def generate_linkedin_post(topic: str) -> str:

    prompt = f"""
    You are an expert LinkedIn content strategist
    and professional content writer.

    Create a high-quality LinkedIn post on this topic:

    {topic}

    Requirements:
    1. Start with an engaging hook.
    2. Explain the topic clearly.
    3. Include practical insights.
    4. Use a professional and conversational tone.
    5. Avoid generic AI-style language.
    6. End with a meaningful question.
    7. Add relevant hashtags.

    Return only the LinkedIn post.
    """

    response = client.generate(
        prompt=prompt,
        model="auto"
    )

    print(response)
    return response
