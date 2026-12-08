import httpx
from fastapi import APIRouter, HTTPException, Depends
from services.llm_service import model_name, select_model
from schemas import ModelSelection
from config import ALLOWED_MODELS, OLLAMA_BASE_URL, GEMINI_API_KEY, GEMINI_MODEL
from routers.auth import get_current_user
from models import User

router = APIRouter(prefix="/api/models", tags=["LLM settings"])

@router.get("")
async def models(user: User = Depends(get_current_user)):
    local_models = ALLOWED_MODELS - {GEMINI_MODEL}
    try:
        async with httpx.AsyncClient(timeout=3) as client:
            response = await client.get(f"{OLLAMA_BASE_URL}/api/tags"); response.raise_for_status()
            installed = {m["name"] for m in response.json().get("models", [])}
        status = {name: any(item == name or item.startswith(name + ":") for item in installed) for name in local_models}
        embedding_installed = any(item == "nomic-embed-text" or item.startswith("nomic-embed-text:") for item in installed)
    except Exception:
        status = {name: False for name in local_models}
        embedding_installed = False
    available = [
        {"id": name, "label": "Qwen 2.5 (3B)" if name.startswith("qwen") else "Llama 3.2 (3B)", "provider": "Ollama", "installed": status[name], "configured": status[name], "cloud": False}
        for name in sorted(local_models)
    ]
    available.append({"id": GEMINI_MODEL, "label": "Gemini 3.5 Flash-Lite", "provider": "Google Gemini API", "installed": bool(GEMINI_API_KEY), "configured": bool(GEMINI_API_KEY), "cloud": True})
    return {"available": available, "selected": model_name(), "embedding_model": "nomic-embed-text", "embedding_installed": embedding_installed}

@router.post("/select")
async def choose(payload: ModelSelection, user: User = Depends(get_current_user)):
    try: chosen = select_model(payload.model)
    except ValueError as exc: raise HTTPException(422, str(exc))
    if chosen == GEMINI_MODEL:
        configured = bool(GEMINI_API_KEY)
        message = "Gemini 3.5 Flash-Lite selected. Requests send selected paper text to Google's Gemini API." if configured else "Gemini selected. Set GEMINI_API_KEY in backend/.env and restart FastAPI to use it."
        return {"selected": chosen, "installed": configured, "configured": configured, "message": message}
    try:
        async with httpx.AsyncClient(timeout=3) as client:
            tags = (await client.get(f"{OLLAMA_BASE_URL}/api/tags")).json().get("models", [])
        installed = any(m["name"] == chosen or m["name"].startswith(chosen + ":") for m in tags)
    except Exception: installed = False
    return {"selected": chosen, "installed": installed, "message": "Model selected." if installed else "Model selected in settings; install it and start Ollama before generating answers."}
