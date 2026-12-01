
import os
import uuid
from datetime import datetime, timezone
from dotenv import load_dotenv

from llm_client import generate_with_usage
from database import collection
from monitor import monitored_db_call

load_dotenv()


def estimate_cost(input_tokens, output_tokens, provider):
    if provider == "ollama":
        return 0.0

    if input_tokens is None or output_tokens is None:
        return None

    input_rate = float(os.getenv("INPUT_COST_PER_MILLION", 0))
    output_rate = float(os.getenv("OUTPUT_COST_PER_MILLION", 0))

    cost = (
        input_tokens * input_rate +
        output_tokens * output_rate
    ) / 1_000_000

    return round(cost, 8)


def main():
    prompt = input("Enter your prompt: ")

    response = generate_with_usage(prompt)

    cost = estimate_cost(
        response["input_tokens"],
        response["output_tokens"],
        response["provider"]
    )

    request_id = str(uuid.uuid4())

    document = {
        "request_id": request_id,
        "timestamp": datetime.now(timezone.utc),
        "prompt": prompt,
        "response": response["answer"],
        "provider": response["provider"],
        "model": response["model"],
        "input_tokens": response["input_tokens"],
        "output_tokens": response["output_tokens"],
        "total_tokens": response["total_tokens"],
        "llm_latency_ms": response["llm_latency_ms"],
        "estimated_cost": cost
    }

    db_result = monitored_db_call(
        "insert_llm_log",
        lambda: collection.update_one(
            {"request_id": request_id},
            {"$setOnInsert": document},
            upsert=True
        )
    )

    print("\n--- LLM Response ---")
    print(response["answer"])

    print("\n--- Monitoring Metrics ---")
    print("Provider:", response["provider"])
    print("Model:", response["model"])
    print("Input Tokens:", response["input_tokens"])
    print("Output Tokens:", response["output_tokens"])
    print("Total Tokens:", response["total_tokens"])
    print("LLM Latency:", response["llm_latency_ms"], "ms")
    print("Estimated Cost:", cost)
    print("MongoDB Latency:", db_result["latency_ms"], "ms")
    print("DB Attempts:", db_result["attempts"])
    print("MongoDB Document ID:", db_result["result"].upserted_id)


if __name__ == "__main__":
    main()
