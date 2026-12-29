"""Small Ollama client shared by Modules C and D."""
import os
import requests
from dotenv import load_dotenv

load_dotenv()
BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
MODEL = os.getenv("OLLAMA_MODEL", "qwen3.5:2b")
NUM_CTX = max(2048, int(os.getenv("OLLAMA_NUM_CTX", "4096")))
TEMPERATURE = min(2.0, max(0.0, float(os.getenv("OLLAMA_TEMPERATURE", "0.1"))))
SEED_VALUE = os.getenv("OLLAMA_SEED", "7")
KEEP_ALIVE = os.getenv("OLLAMA_KEEP_ALIVE", "30m")


def generate(prompt: str, *, system: str = "", timeout: int = 180) -> str:
    """Generate a controlled, non-streaming response from local Ollama."""
    options = {"num_ctx": NUM_CTX, "temperature": TEMPERATURE}
    if SEED_VALUE.strip():
        try:
            options["seed"] = int(SEED_VALUE)
        except ValueError as exc:
            raise ValueError("OLLAMA_SEED must be an integer or an empty value.") from exc
    payload = {
        "model": MODEL, "prompt": prompt, "stream": False,
        "options": options, "keep_alive": KEEP_ALIVE,
    }
    if system:
        payload["system"] = system
    try:
        response = requests.post(f"{BASE_URL}/api/generate", json=payload, timeout=timeout)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(
            f"Could not reach Ollama at {BASE_URL}. Start Ollama and pull model "
            f"'{MODEL}'. Details: {exc}"
        ) from exc
    try:
        data = response.json()
    except ValueError as exc:
        raise RuntimeError("Ollama returned an invalid JSON response.") from exc
    answer = data.get("response", "").strip()
    if not answer:
        raise RuntimeError(
            f"Ollama returned an empty response for model '{MODEL}'. "
            "Check the Ollama terminal and model availability."
        )
    return answer
