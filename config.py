# OpenRouter Pricing per token (Prompt / Completion)
MODEL_PRICING = {
    "openai/gpt-5-mini": {"prompt": 0.00000015, "completion": 0.00000060},
    "openai/gpt-5-nano": {"prompt": 0.00000005, "completion": 0.00000020},
    "openai/gpt-5":      {"prompt": 0.00000125, "completion": 0.00000500}
}

DEFAULT_MODEL = "openai/gpt-5-mini"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"