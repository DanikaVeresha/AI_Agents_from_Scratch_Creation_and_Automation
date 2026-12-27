"""Налаштування агента."""
import os

from dotenv import load_dotenv

load_dotenv()

GEMINI_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
OPENAI_KEY = os.getenv("OPENAI_API_KEY") or os.getenv("OPEN_API_KEY")

BASE_MODEL = os.getenv("BASE_MODEL", "gemini-3.5-flash-lite").strip()
FALLBACK_MODELS = [
    m.strip() for m in os.getenv("FALLBACK_MODELS", "").replace('"', "").split(",") if m.strip()
]
# порядок перемикання: основна модель, далі запасні зі списку
MODELS = [BASE_MODEL, *[m for m in FALLBACK_MODELS if m != BASE_MODEL]]

OPENAI_PREFIXES = ("gpt", "o1", "o3", "o4", "chatgpt")

TEMPERATURE = 0
MAX_OUTPUT_TOKENS = 2000
RETRIES_PER_MODEL = 2  # спроб на одну модель до перемикання на наступну
RETRY_BASE_DELAY = 3  # секунд; зростає як 3, 6, ...
STEP_PAUSE = 1.0
DEFAULT_MAX_STEPS = 5


def provider_of(model: str) -> str:
    return "openai" if model.startswith(OPENAI_PREFIXES) else "google"


def key_for(model: str) -> str | None:
    return OPENAI_KEY if provider_of(model) == "openai" else GEMINI_KEY
