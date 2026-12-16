"""Small Ollama client shared by Modules C and D."""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")


def generate(prompt: str, *, system: str = "", timeout: int = 180) -> str:
    """Generate a response from a locally running Ollama model."""
    payload = {"model": MODEL, "prompt": prompt, "stream": False}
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
    data = response.json()
    return data.get("response", "").strip()
