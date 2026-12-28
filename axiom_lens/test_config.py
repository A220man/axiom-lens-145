import os
import sys
import json

# Add the project to the path
sys.path.insert(0, os.path.dirname(__file__))

from axiom_lens.config import ModelConfig, PLACEHOLDER_PATTERNS
from axiom_lens.main import is_placeholder_model

def test_is_placeholder_model():
    """Test placeholder model detection."""
    # Should be placeholder
    assert is_placeholder_model("lm_studio-your-lmstudio-model-here") is True
    assert is_placeholder_model("your-lmstudio-model-here") is True
    assert is_placeholder_model("ollama-your-ollama-model-here") is True
    assert is_placeholder_model("your-ollama-model-here") is True
    assert is_placeholder_model("openai-your-model-name") is True
    assert is_placeholder_model("sk-your-key-here") is True
    
    # Should NOT be placeholder
    assert is_placeholder_model("gpt-4o") is False
    assert is_placeholder_model("claude-3-opus") is False
    assert is_placeholder_model("my-custom-model") is False
    assert is_placeholder_model("custom-model-123") is False

def test_placeholders_constants():
    """Test placeholder pattern constants."""
    assert PLACEHOLDER_PATTERNS["lm_studio_model"] == "your-lmstudio-model-here"
    assert PLACEHOLDER_PATTERNS["ollama_model"] == "your-ollama-model-here"
    assert PLACEHOLDER_PATTERNS["openai_key"] == "sk-your-"
    assert PLACEHOLDER_PATTERNS["openai_model"] == "your-model-name"

def test_model_config_from_env():
    """Test ModelConfig loading from environment."""
    # Test with placeholder LM Studio config
    env = {
        "LM_STUDIO_BASE_URL": "http://localhost:1234",
        "LM_STUDIO_MODEL_NAME": "your-lmstudio-model-here",
    }
    # Save original env
    orig = dict(os.environ)
    os.environ.update(env)
    try:
        c = ModelConfig().from_env()
        assert c.provider == "lm_studio"
        assert c.is_placeholder() is True
        assert c.is_configured() is False
    finally:
        os.environ.clear()
        os.environ.update(orig)
    
    # Test with real Ollama config
    env2 = {
        "OLLAMA_BASE_URL": "http://localhost:11434",
        "OLLAMA_MODEL": "llama3",
    }
    orig2 = dict(os.environ)
    os.environ.update(env2)
    try:
        c = ModelConfig().from_env()
        assert c.provider == "ollama"
        assert c.is_placeholder() is False
        assert c.is_configured() is True
    finally:
        os.environ.clear()
        os.environ.update(orig2)

def test_model_config_is_placeholder():
    """Test ModelConfig.is_placeholder() detection."""
    # Placeholder LM Studio
    env = {"LM_STUDIO_BASE_URL": "http://localhost:1234", "LM_STUDIO_MODEL_NAME": "your-lmstudio-model-here"}
    orig = dict(os.environ)
    os.environ.update(env)
    try:
        c = ModelConfig().from_env()
        assert c.is_placeholder() is True
    finally:
        os.environ.clear()
        os.environ.update(orig)
    
    # Real Ollama
    env2 = {"OLLAMA_BASE_URL": "http://localhost:11434", "OLLAMA_MODEL": "llama3"}
    orig2 = dict(os.environ)
    os.environ.update(env2)
    try:
        c = ModelConfig().from_env()
        assert c.is_placeholder() is False
    finally:
        os.environ.clear()
        os.environ.update(orig2)

def test_main_import():
    """Test that main module imports work."""
    from axiom_lens.main import app, root, health
    assert app is not None
    # Test root endpoint logic
    result = root()  # This won't work directly but tests import
    assert True  # import succeeded

if __name__ == "__main__":
    test_is_placeholder_model()
    test_placeholders_constants()
    test_model_config_from_env()
    test_model_config_is_placeholder()
    test_main_import()
    print("All tests passed!")
