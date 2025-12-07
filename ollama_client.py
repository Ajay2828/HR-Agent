import json
import os
import re
import requests
from requests.exceptions import RequestException

OLLAMA_URL = os.getenv('OLLAMA_URL', 'http://localhost:11434')


def clean_json_string(s: str) -> str:
    """Remove common Markdown fences and whitespace around JSON."""
    if not isinstance(s, str):
        return s

    s = s.strip()

    # Remove ```json ... ``` or ```...```
    if s.startswith("```"):
        s = re.sub(r"```json|```", "", s).strip()

    # Remove accidental trailing commas before closing brackets
    s = re.sub(r",\s*([\]}])", r"\1", s)

    return s


def call_ollama(prompt: str, model: str = 'phi3'):
    url = f"{OLLAMA_URL}/api/generate"
    payload = {
        "model": model,
        "prompt": prompt,
        "format": "json",     #Force pure JSON output
        "stream": False
    }
    try:
        r = requests.post(url, json=payload)
        r.raise_for_status()
        return r.json()
    except RequestException as e:
        return {"error": str(e)}


def call_ollama_text(prompt: str, **kwargs) -> str:
    """Extract text from Ollama JSON response reliably."""
    rr = call_ollama(prompt, **kwargs)

    # Most models return "response"
    if isinstance(rr, dict) and "response" in rr:
        clean = clean_json_string(rr["response"])
        return clean

    # Some return "text"
    if isinstance(rr, dict) and "text" in rr:
        clean = clean_json_string(rr["text"])
        return clean

    # Some return list-based chunks
    if isinstance(rr, dict) and "output" in rr and isinstance(rr["output"], list):
        joined = "\n".join([o.get("content", "") for o in rr["output"]])
        return clean_json_string(joined)

    # fallback
    return clean_json_string(str(rr))
