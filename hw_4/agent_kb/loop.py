import time
from dataclasses import dataclass, field
from typing import Callable

from . import config
from .llm import ask_model
from .schema import Step
from .tools import Toolbox


@dataclass
class RunResult:
    status: str
    answer: str | None = None
    journal: list[str] = field(default_factory=list)


def run(request: str,
        max_steps: int = config.DEFAULT_MAX_STEPS,
        ask: Callable[[str], Step | None] = ask_model,
        tools: dict[str, Callable[[str], str]] | None = None) -> RunResult:
    tools = tools if tools is not None else Toolbox().registry
    journal: list[str] = []
    for step_no in range(1, max_steps + 1):
        prompt = f"<data>{request}</data>\n\nЖурнал кроків:\n" + ("\n".join(journal) or "(порожньо)")
        step = ask(prompt)
        if step is None:
            print(f"\n--- Крок {step_no} ---\nМодель відповіла не за схемою, крок пропущено")
            journal.append(f"{step_no}. ПОМИЛКА: відповідь не за схемою")
            continue
        print(f"\n--- Крок {step_no} ---\nДумка: {step.thought}\nДія:   {step.action}({step.argument!r})")
        if step.action == "finish":
            print(f"\nГОТОВО. Чернетка відповіді:\n{step.argument}")
            return RunResult("finished", step.argument, journal)
        observation = tools[step.action](step.argument)
        print(f"Спостереження: {observation}")
        journal.append(f"{step_no}. {step.action}({step.argument}) -> {observation}")
        time.sleep(config.STEP_PAUSE)
    print(f"\nЗУПИНКА: вичерпано ліміт у {max_steps} кроки(ів). Передаємо людині.")
    return RunResult("step_limit", None, journal)
