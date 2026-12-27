"""Виклик моделі з повторами та перемиканням на запасні моделі."""
import time

from . import config
from .prompts import SYSTEM
from .schema import Step

_clients: dict = {}  # клієнти створюються один раз на провайдера
_current = 0  # індекс активної моделі в config.MODELS; після перемикання лишається на ній


def _call_google(model: str, prompt: str) -> Step | None:
    from google import genai
    from google.genai import types

    client = _clients.get("google") or _clients.setdefault("google", genai.Client(api_key=config.key_for(model)))
    resp = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM,
            temperature=config.TEMPERATURE,
            max_output_tokens=config.MAX_OUTPUT_TOKENS,
            response_mime_type="application/json",
            response_schema=Step,
        ),
    )
    return resp.parsed


def _call_openai(model: str, prompt: str) -> Step | None:
    from openai import OpenAI

    client = _clients.get("openai") or _clients.setdefault("openai", OpenAI(api_key=config.key_for(model)))
    resp = client.beta.chat.completions.parse(
        model=model,
        temperature=config.TEMPERATURE,
        max_completion_tokens=config.MAX_OUTPUT_TOKENS,
        messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
        response_format=Step,
    )
    return resp.choices[0].message.parsed


_CALLERS = {"google": _call_google, "openai": _call_openai}


def ask_model(prompt: str) -> Step | None:
    global _current
    for idx in range(_current, len(config.MODELS)):
        model = config.MODELS[idx]
        if not config.key_for(model):
            print(f"[пропуск] {model}: немає ключа в .env")
            continue
        for attempt in range(config.RETRIES_PER_MODEL):
            try:
                step = _CALLERS[config.provider_of(model)](model, prompt)
                _current = idx
                return step
            except Exception as err:
                print(f"[{model}, повтор {attempt + 1}] {str(err)[:200]}")
                time.sleep(2 ** attempt * config.RETRY_BASE_DELAY)
        if idx + 1 < len(config.MODELS):
            print(f"[перемикання] {model} недоступна → {config.MODELS[idx + 1]}")
    return None
