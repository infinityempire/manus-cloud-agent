import os, requests

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

class LLMError(Exception): pass

def chat(prompt: str) -> str:
    if not GROQ_API_KEY: raise LLMError("Missing GROQ_API_KEY")
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    body = {
        "model": MODEL,
        "messages": [
            {"role":"system","content":"You are Manus Cloud Agent. Answer concisely; Hebrew if user speaks Hebrew."},
            {"role":"user","content": prompt}
        ],
        "temperature": 0.3
    }
    r = requests.post(url, json=body, headers=headers, timeout=60)
    if r.status_code != 200:
        raise LLMError(f"HTTP {r.status_code}: {r.text[:200]}")
    return r.json()["choices"][0]["message"]["content"].strip()

