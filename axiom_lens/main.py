from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import os

app = FastAPI(title="axiom-lens-145", description="Autonomous Hacking Agent for Red Team", version="0.1.0")

# Placeholder model identifiers across provider
PLACEHOLDER_MODELS = {
    "lm_studio": {"models": ["your-lmstudio-model-here"], "bases": ["http://localhost:1234"]},
    "ollama": {"models": ["your-ollama-model-here"], "names": ["your-ollama-model-here"]},
    "openai": {"models": ["your-model-name"], "api_keys": ["sk-your-key-here"]},
}

def is_placeholder_model(model_id: str) -> bool:
    """Check if a model ID is a placeholder that should be rejected."""
    if not model_id:
        return False
    model_lower = model_id.lower()
    for provider, pdata in PLACEHOLDER_MODELS.items():
        for pm in pdata.get("models", []):
            if pm.lower() in model_lower:
                return True
        for pb in pdata.get("bases", []):
            if pb.lower() in model_lower:
                return True
        for pn in pdata.get("names", []):
            if pn.lower() in model_lower:
                return True
    # Also check for OpenAI key placeholder pattern directly
    if model_lower.startswith("sk-your-"):
        return True
    return False

def is_placeholder_config(env_vars: dict) -> bool:
    """Check if environment configuration uses only placeholder models/keys."""
    # Check for LM Studio placeholder
    lmstudio_base = env_vars.get("LM_STUDIO_BASE_URL", "")
    lmstudio_model = env_vars.get("LM_STUDIO_MODEL_NAME", "")
    if lmstudio_base and "localhost" in lmstudio_base.lower() and not lmstudio_model:
        return True
    if lmstudio_model and is_placeholder_model(lmstudio_model):
        return True
    
    # Check for Ollama placeholder
    ollama_model = env_vars.get("OLLAMA_MODEL", "")
    if ollama_model and is_placeholder_model(ollama_model):
        return True
    
    # Check for OpenAI placeholder key
    openai_key = env_vars.get("OPENAI_API_KEY", "")
    if openai_key and openai_key.startswith("sk-your"):
        return True
    
    return False

class ModelConfigRequest(BaseModel):
    model_id: str

@app.get("/")
async def root():
    """Root endpoint - service health check."""
    return {"message": "axiom-lens-145 service is running", "version": "0.1.0"}

@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy", "service": "axiom-lens-145"}

@app.get("/model/config")
async def get_model_config(
    model_id: str = Query(..., description="Model identifier to validate"),
):
    """
    Validate model configuration.
    
    Returns acceptance/rejection status for the model.
    Fresh installs with placeholder models are rejected with guidance.
    """
    if is_placeholder_model(model_id):
        raise HTTPException(
            status_code=400,
            detail={
                "error": "placeholder_model",
                "message": f"Model '{model_id}' appears to be a placeholder configuration. "
                          "Please configure a real model with valid credentials.",
                "guidance": "Use --model flag or configure a real model in .env with proper base URL and model name/credentials.",
            },
        )
    
    return {
        "model_id": model_id,
        "valid": True,
        "message": "Model configuration is valid.",
    }

@app.post("/model/config/validate")
async def validate_model_config(req: ModelConfigRequest):
    """Validate a model configuration request."""
    model_id = req.model_id
    if not model_id:
        raise HTTPException(status_code=400, detail="model_id is required")
    if is_placeholder_model(model_id):
        raise HTTPException(
            status_code=400,
            detail={
                "error": "placeholder_model",
                "message": f"Model '{model_id}' is a placeholder and cannot be used.",
                "guidance": "Provide a real model identifier with valid credentials.",
            },
        )
    return {"model_id": model_id, "valid": True, "message": "Model is valid for use."}
