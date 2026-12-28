import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class LLMClient:

    def __init__(self):
        self.client = OpenAI(
            api_key=os.getenv("FREELLMAPI_API_KEY"),
            base_url=os.getenv("FREELLMAPI_BASE_URL")
        )

    def generate(self, prompt, model):
        response = self.client.chat.completions.with_raw_response.create(
            model=model,
            messages=[
                {"role":"user", "content": prompt}
            ],
            temperature=0.7
        )
        model = response.headers.get("x-routed-via")
        response = response.parse()
        print(model)
        return response.choices[0].message.content + '\n\n\n' + f"Created by: {model}"