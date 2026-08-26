import requests
from config import MODEL_PRICING, OPENROUTER_URL

def call_openrouter_api(
    api_key: str,
    model: str,
    messages: list[dict],
    temperature: float,
    max_tokens: int
) -> tuple[str, float, dict]:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8501",
        "X-Title": "PrepPulse Interview App"
    }
    
    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens
    }

    try:
        response = requests.post(
            OPENROUTER_URL, 
            headers=headers, 
            json=payload,  # requests handles json serialization automatically
            timeout=45
        )
        response.raise_for_status()
        data = response.json()
        
        # Safe extraction of message choice
        choices = data.get("choices", [])
        if not choices:
            return "Error: OpenRouter returned an empty choices array.", 0.0, {}

        message = choices[0].get("message", {})
        
        # Fix: Safely extract content, falling back to 'reasoning' or an error string if content is None
        reply = message.get("content")
        if reply is None:
            reply = message.get("reasoning") or "Error: Model returned an empty response."

        # Safe extraction of usage metadata
        usage = data.get("usage") or {"prompt_tokens": 0, "completion_tokens": 0}
        prompt_tokens = usage.get("prompt_tokens", 0)
        completion_tokens = usage.get("completion_tokens", 0)

        # Calculate real token cost with defensive fallback
        rates = MODEL_PRICING.get(model, MODEL_PRICING.get("openai/gpt-5-mini", {"prompt": 0.0, "completion": 0.0}))
        cost = (prompt_tokens * rates.get("prompt", 0.0)) + (completion_tokens * rates.get("completion", 0.0))

        return reply, cost, usage

    except requests.exceptions.RequestException as e:
        return f"API Connection Error: {str(e)}", 0.0, {}
    except Exception as e:
        return f"Unexpected Error: {str(e)}", 0.0, {}