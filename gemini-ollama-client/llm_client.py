
import os
from dotenv import load_dotenv
from google import genai
from openai import OpenAI

load_dotenv()

provider = os.getenv("LLM_PROVIDER", "gemini").lower()

if provider == "gemini":
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError("Add GEMINI_API_KEY to the .env file")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    client = genai.Client(api_key=key)

elif provider == "ollama":
    model = os.getenv("OLLAMA_MODEL", "llama3.2")
    url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
    client = OpenAI(base_url=url, api_key="ollama")

else:
    raise ValueError("Choose gemini or ollama in .env")

def generate(prompt):
    if provider == "gemini":
        result = client.models.generate_content(
            model=model,
            contents=prompt
        )
        return result.text
    else:
        result = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}]
        )
        return result.choices[0].message.content

if __name__ == "__main__":
    question = "Explain Generative AI in three simple points."
    print("Provider:", provider)
    print("Model:", model)
    print(generate(question))
