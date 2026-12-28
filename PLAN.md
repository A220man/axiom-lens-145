# Product development plan

Each round completes one feature or repair. Future items are planned, not implemented claims.

## Current round

model-config-validation

## Roadmap

### model-config-validation — Model configuration placeholder validation

Status: done

Acceptance:
- Fresh install with stock placeholder model cannot start an engagement - rejected with clear error
- Existing .env with stock placeholder lines is detected at runtime and excluded/prompted, without breaking real configurations
- Real model configurations (gpt-4o, claude-3-opus, custom models) work correctly
- OpenAI API key placeholders (sk-your-...) are detected and rejected
- LM Studio placeholder models (your-lmstudio-model-here) are detected and rejected
- Ollama placeholder models (your-ollama-model-here) are detected and rejected

Implementation: `axiom_lens/main.py - FastAPI routes with placeholder detection`, `axiom_lens/config.py - ModelConfig class with from_env(), is_placeholder(), is_configured()`, `.env.example - documented example configuration file`

Tests: `axiom_lens/test_config.py - 5 tests covering placeholder detection, config loading, and main imports`

