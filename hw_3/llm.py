import time

from config import BASE_MODEL, GEMINI_KEY, OPENAI_KEY


def _call_google(prompt: str, system: str, model: str, temperature: float, max_tokens: int, schema=None) -> dict:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=GEMINI_KEY)
    resp = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=system or None,
            temperature=temperature,
            max_output_tokens=max_tokens,
            **({"response_mime_type": "application/json", "response_schema": schema} if schema else {}),
        ),
    )
    usage = resp.usage_metadata
    return {
        "parsed": resp.parsed if schema else None,
        "provider": "google",
        "model": model,
        "text": resp.text or "",
        "input_tokens": (usage.prompt_token_count or 0) if usage else 0,
        "output_tokens": (usage.candidates_token_count or 0) if usage else 0,
    }


def _call_openai(prompt: str, system: str, model: str, temperature: float, max_tokens: int, schema=None) -> dict:
    from openai import OpenAI

    client = OpenAI(api_key=OPENAI_KEY)
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    if schema:
        resp = client.beta.chat.completions.parse(
            model=model,
            temperature=temperature,
            max_completion_tokens=max_tokens,
            messages=messages,
            response_format=schema,
        )
    else:
        resp = client.chat.completions.create(
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            messages=messages,
        )
    return {
        "parsed": resp.choices[0].message.parsed if schema else None,
        "provider": "openai",
        "model": model,
        "text": resp.choices[0].message.content or "",
        "input_tokens": resp.usage.prompt_tokens if resp.usage else 0,
        "output_tokens": resp.usage.completion_tokens if resp.usage else 0,
    }


def _call_anthropic(prompt: str, system: str, model: str, temperature: float, max_tokens: int, schema=None) -> dict:
    import anthropic

    client = anthropic.Anthropic()
    resp = client.messages.create(
        model=model,
        system=system,
        max_tokens=max_tokens,
        temperature=temperature,
        messages=[{"role": "user", "content": prompt}],
    )
    return {
        "parsed": None,
        "provider": "anthropic",
        "model": model,
        "text": resp.content[0].text if resp.content else "",
        "input_tokens": resp.usage.input_tokens if resp.usage else 0,
        "output_tokens": resp.usage.output_tokens if resp.usage else 0,
    }


DEFAULT_MODELS = {
    "google": BASE_MODEL,
    "openai": "gpt-4.1-mini",
    "anthropic": "claude-sonnet-4-5",
}

PROVIDERS = {
    "google": _call_google,
    "openai": _call_openai,
    "anthropic": _call_anthropic,
}

TRANSIENT_MARKERS = ("429", "500", "502", "503", "529", "timeout", "RESOURCE_EXHAUSTED")


def llm(
    prompt: str,
    system: str = "",
    provider: str = "google",
    model: str | None = None,
    temperature: float = 0.0,
    max_tokens: int = 300,
    retries: int = 3,
    schema=None,
) -> dict:
    """Уніфікований виклик LLM із retry при 429 / 500 / 503."""
    if provider not in PROVIDERS:
        raise ValueError(f"Невідомий провайдер: {provider}. Доступні: {list(PROVIDERS)}")
    chosen_model = model or DEFAULT_MODELS[provider]

    for attempt in range(retries):
        try:
            return PROVIDERS[provider](prompt, system, chosen_model, temperature, max_tokens, schema)
        except Exception as err:
            msg = str(err)
            transient = any(code in msg for code in TRANSIENT_MARKERS)
            if transient and attempt < retries - 1:
                wait = 2 ** attempt  # 1, 2, 4 секунди
                print(f"[retry {attempt + 1}/{retries - 1}] Тимчасова помилка ({msg[:80]}). Чекаємо {wait} с...")
                time.sleep(wait)
                continue
            raise


if __name__ == "__main__":
    res = llm(
        prompt="<data>Доставка зайняла 5 днів, але товар чудовий.</data>",
        system="Визнач тональність відгуку (позитивний / нейтральний / негативний) одним словом.",
        provider="google",
    )
    print(res)
