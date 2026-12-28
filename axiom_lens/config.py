import os
from typing import Optional, Dict, Any

# Provider configuration defaults
PROVIDER_DEFAULTS = {
    "lm_studio": {
        "base_url_env": "LM_STUDIO_BASE_URL",
        "model_env": "LM_STUDIO_MODEL_NAME",
        "default_base": "http://localhost:1234",
    },
    "ollama": {
        "base_url_env": "OLLAMA_BASE_URL",
        "model_env": "OLLAMA_MODEL",
        "default_base": "http://localhost:11434",
    },
    "openai": {
        "api_key_env": "OPENAI_API_KEY",
        "model_env": "OPENAI_MODEL",
    },
}

# Placeholder detection patterns
PLACEHOLDER_PATTERNS = {
    "lm_studio_model": "your-lmstudio-model-here",
    "ollama_model": "your-ollama-model-here",
    "openai_key": "sk-your-",
    "openai_model": "your-model-name",
}

class ModelConfig:
    """Model configuration handler with placeholder detection."""
    
    def __init__(self):
        self.provider: Optional[str] = None
        self.base_url: Optional[str] = None
        self.model_name: Optional[str] = None
        self.api_key: Optional[str] = None
        self.initialized = False
    
    def from_env(self) -> "ModelConfig":
        """Load configuration from environment variables."""
        # Try LM Studio
        ls_base = os.environ.get("LM_STUDIO_BASE_URL")
        ls_model = os.environ.get("LM_STUDIO_MODEL_NAME")
        if ls_base:
            self.provider = "lm_studio"
            self.base_url = ls_base or PROVIDER_DEFAULTS["lm_studio"]["default_base"]
            self.model_name = ls_model
        
        # Try Ollama
        ol_base = os.environ.get("OLLAMA_BASE_URL")
        ol_model = os.environ.get("OLLAMA_MODEL")
        if ol_base and not self.provider:
            self.provider = "ollama"
            self.base_url = ol_base
            self.model_name = ol_model
        
        # Try OpenAI
        oa_key = os.environ.get("OPENAI_API_KEY")
        oa_model = os.environ.get("OPENAI_MODEL")
        if oa_key and not self.provider:
            self.provider = "openai"
            self.api_key = oa_key
            self.model_name = oa_model
        
        self.initialized = True
        return self
    
    def is_placeholder(self) -> bool:
        """Check if the current configuration uses placeholder values."""
        if not self.initialized:
            return False
        
        if self.provider == "lm_studio":
            model = self.model_name or ""
            # Check model name is not a placeholder
            if model.lower() == PLACEHOLDER_PATTERNS["lm_studio_model"].lower():
                return True
            # Check base URL is localhost without real model
            if self.base_url and "localhost" in self.base_url.lower() and not model:
                return True
        
        if self.provider == "ollama":
            model = self.model_name or ""
            if model.lower() == PLACEHOLDER_PATTERNS["ollama_model"].lower():
                return True
        
        if self.provider == "openai":
            key = self.api_key or ""
            if key.startswith(PLACEHOLDER_PATTERNS["openai_key"]):
                return True
            model = self.model_name or ""
            if model.lower() == PLACEHOLDER_PATTERNS["openai_model"].lower():
                return True
        
        return False
    
    def is_configured(self) -> bool:
        """Check if configuration has real (non-placeholder) values."""
        if not self.initialized:
            return False
        return not self.is_placeholder()
    
    def get_effective_config(self) -> Dict[str, Any]:
        """Get the effective configuration, using defaults where appropriate."""
        if not self.initialized:
            return {}
        
        config = {}
        if self.provider:
            config["provider"] = self.provider
        if self.base_url:
            config["base_url"] = self.base_url
        if self.model_name:
            config["model_name"] = self.model_name
        if self.api_key and self.provider == "openai":
            config["api_key"] = self.api_key
        
        return config

# Global config instance
config = ModelConfig()
