import sys

from . import config
from .loop import run
from .prompts import SCENARIOS


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    scenario = argv[0] if argv else "1"
    if scenario not in SCENARIOS:
        sys.exit(f"Невідомий сценарій {scenario!r}. Доступні: {', '.join(SCENARIOS)}")
    request, max_steps = SCENARIOS[scenario]
    print(f"Моделі: {' → '.join(config.MODELS)} · Сценарій {scenario}: {request}")
    run(request, max_steps=max_steps or config.DEFAULT_MAX_STEPS)
