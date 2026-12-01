
import os
import time
from dotenv import load_dotenv
from google import genai
from openai import OpenAI

load_dotenv()

provider = os.getenv("LLM_PROVIDER", "ollama").lower()

if provider == "gemini":
    client = genai.Client(
        api_key=os.getenv("GEMINI_API_KEY")
    )
    model = os.getenv("GEMINI_MODEL")

else:
    client = OpenAI(
        base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
        api_key="ollama",
        timeout=60.0,
        max_retries=0
    )
    model = os.getenv("OLLAMA_MODEL", "llama3.2")


def generate_with_usage(prompt):
    start_time = time.perf_counter()

    if provider == "gemini":
        response = client.models.generate_content(
            model=model,
            contents=prompt
        )

        answer = response.text
        usage = response.usage_metadata

        input_tokens = usage.prompt_token_count if usage else None
        output_tokens = usage.candidates_token_count if usage else None
        total_tokens = usage.total_token_count if usage else None

    else:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}]
        )

        answer = response.choices[0].message.content
        usage = response.usage

        input_tokens = usage.prompt_tokens if usage else None
        output_tokens = usage.completion_tokens if usage else None
        total_tokens = usage.total_tokens if usage else None

    latency = (time.perf_counter() - start_time) * 1000

    return {
        "answer": answer,
        "provider": provider,
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "llm_latency_ms": round(latency, 2)
    }


def generate(prompt):
    return generate_with_usage(prompt)["answer"]
