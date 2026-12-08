"""One place for Ollama/Gemini model calls and model selection."""
from functools import lru_cache
import httpx
from langchain_ollama import ChatOllama
from config import ALLOWED_MODELS, DEFAULT_MODEL, GEMINI_API_KEY, GEMINI_MODEL, OLLAMA_BASE_URL

_selected_model = DEFAULT_MODEL if DEFAULT_MODEL in ALLOWED_MODELS else "qwen2.5:3b"

def model_name():
    return _selected_model

def select_model(name: str):
    global _selected_model
    if name not in ALLOWED_MODELS:
        raise ValueError("Choose Qwen 2.5 3B, Llama 3.2 3B, or Gemini 3.5 Flash-Lite.")
    _selected_model = name
    get_llm.cache_clear()
    return _selected_model

@lru_cache(maxsize=2)
def get_llm(name: str | None = None):
    chosen = name or _selected_model
    if chosen not in ALLOWED_MODELS or chosen == GEMINI_MODEL:
        raise ValueError("This model does not use the local Ollama client.")
    return ChatOllama(
        model=chosen,
        base_url=OLLAMA_BASE_URL,
        temperature=0.2,
        num_predict=1200,
    )

def generate(prompt: str) -> str:
    if _selected_model == GEMINI_MODEL:
        if not GEMINI_API_KEY:
            raise RuntimeError("Gemini 3.5 Flash-Lite needs a backend API key. Set GEMINI_API_KEY in backend/.env and restart FastAPI.")
        try:
            response = httpx.post(
                "https://generativelanguage.googleapis.com/v1beta/interactions",
                headers={"x-goog-api-key": GEMINI_API_KEY},
                json={
                    "model": GEMINI_MODEL,
                    "input": prompt,
                    "store": False,
                    "generation_config": {"temperature": 0.2, "max_output_tokens": 2000},
                },
                timeout=180,
            )
        except httpx.RequestError as exc:
            raise RuntimeError("Could not connect to Google's Gemini API. Check network access and retry.") from exc
        if response.is_error:
            try:
                detail = response.json().get("error", {}).get("message", "")
            except (ValueError, AttributeError):
                detail = ""
            raise RuntimeError(f"Gemini API request failed ({response.status_code}). {detail}".strip())
        payload = response.json()
        text = payload.get("output_text", "")
        if not text:
            output_steps = payload.get("outputs", [])
            text = "".join(
                item.get("text", "")
                for item in output_steps
                if item.get("type") == "text" and isinstance(item.get("text"), str)
            )
        if not text:
            raise RuntimeError("Gemini returned no text. Check the prompt and API key access for Gemini 3.5 Flash-Lite.")
        return text
    response = get_llm().invoke(prompt)
    return response.content if isinstance(response.content, str) else str(response.content)
