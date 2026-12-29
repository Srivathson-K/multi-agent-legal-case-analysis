"""Small Ollama client shared by Modules C and D."""
import os

import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
MODEL = os.getenv("OLLAMA_MODEL", "qwen3.5:2b")
NUM_CTX = int(os.getenv("OLLAMA_NUM_CTX", "4096"))


def generate(prompt: str, *, system: str = "", timeout: int = 180) -> str:
    """Generate a non-streaming response from the locally running Ollama model."""
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {"num_ctx": NUM_CTX},
    }
    if system:
        payload["system"] = system
    try:
        response = requests.post(
            f"{BASE_URL}/api/generate",
            json=payload,
            timeout=timeout,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(
            f"Could not reach Ollama at {BASE_URL}. Start Ollama and pull model "
            f"'{MODEL}'. Details: {exc}"
        ) from exc

    data = response.json()
    answer = data.get("response", "").strip()
    if not answer:
        raise RuntimeError(
            f"Ollama returned an empty response for model '{MODEL}'. "
            "Check the Ollama terminal and model availability."
        )
    return answer
