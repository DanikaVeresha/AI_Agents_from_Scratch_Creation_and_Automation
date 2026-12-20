import os

from dotenv import load_dotenv

load_dotenv()

GEMINI_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
OPENAI_KEY = os.getenv("OPENAI_API_KEY") or os.getenv("OPEN_API_KEY")
ANTHROPIC_KEY = os.getenv("ANTHROPIC_API_KEY")

BASE_MODEL = os.getenv("BASE_MODEL", "gemini-4-hydrogen").strip()
FALLBACK_MODELS = [
    m.strip() for m in os.getenv("FALLBACK_MODELS", "").replace('"', "").split(",") if m.strip()
]
MODELS = [BASE_MODEL, *[m for m in FALLBACK_MODELS if m != BASE_MODEL]]

# за для уникнення ексепшену 429 (ddos) при надсиланні запитів до LLM, якщо їх багато
REQUEST_PAUSE = 1.0

PRICES = {
    "gemini-4-hydrogen": (0.30, 2.50),
    "gemini-2.5-flash": (0.30, 2.50),
    "gemini-2.5-flash-lite": (0.10, 0.40),
    "gemini-3.5-flash-lite": (0.10, 0.40),
    "gpt-4o-mini": (0.15, 0.60),
}
DEFAULT_PRICE = (0.30, 2.50)

OPENAI_PREFIXES = ("gpt", "o1", "o3", "o4", "chatgpt")
ANTHROPIC_PREFIXES = ("claude",)


def provider_of(model: str) -> str:
    """Визначає провайдера за назвою моделі."""
    if model.startswith(OPENAI_PREFIXES):
        return "openai"
    if model.startswith(ANTHROPIC_PREFIXES):
        return "anthropic"
    return "google"


def key_ok(key: str | None) -> bool:
    return bool(key) and "вставте_свій_ключ" not in key


def validate_keys(models: list[str]) -> None:
    """Перевіряє, що для кожного використаного провайдера є ключ."""
    required = {
        "google": (GEMINI_KEY, "GEMINI_API_KEY"),
        "openai": (OPENAI_KEY, "OPENAI_API_KEY (або OPEN_API_KEY)"),
        "anthropic": (ANTHROPIC_KEY, "ANTHROPIC_API_KEY"),
    }
    for provider in {provider_of(m) for m in models}:
        key, name = required[provider]
        if not key_ok(key):
            raise SystemExit(f"Не знайдено {name} у файлі .env.")


def price_for(model: str) -> tuple[float, float]:
    return PRICES.get(model, DEFAULT_PRICE)


def estimate_cost(model: str, tokens_in: int, tokens_out: int) -> float:
    p_in, p_out = price_for(model)
    return (tokens_in * p_in + tokens_out * p_out) / 1_000_000
