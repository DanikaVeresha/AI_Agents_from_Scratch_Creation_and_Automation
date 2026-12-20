import time
from dataclasses import dataclass, field

from config import GEMINI_KEY, REQUEST_PAUSE, estimate_cost, provider_of
from llm import llm


@dataclass
class CaseResult:
    idx: int
    model: str | None = None
    parsed: object | None = None
    raw: str | None = None
    tokens_in: int = 0
    tokens_out: int = 0
    correct: bool = False
    error: str | None = None


@dataclass
class Summary:
    total: int = 0
    correct: int = 0
    valid_json: int = 0
    tokens_in: int = 0
    tokens_out: int = 0
    cost: float = 0.0
    results: list[CaseResult] = field(default_factory=list)

    @property
    def cost_per_1000(self) -> float:
        return self.cost / self.total * 1000 if self.total else 0.0


def filter_available_gemini(models: list[str]) -> list[str]:
    """Прибирає Gemini-моделі, яких немає в списку доступних для ключа (уникає 404)."""
    if all(provider_of(m) != "google" for m in models):
        return models
    try:
        from google import genai

        available = {m.name.removeprefix("models/") for m in genai.Client(api_key=GEMINI_KEY).models.list()}
    except Exception as e:  # noqa: BLE001
        print(f"Не вдалося отримати список моделей ({type(e).__name__}), пропускаю перевірку.")
        return models
    kept = [m for m in models if provider_of(m) != "google" or m in available]
    for m in models:
        if m not in kept:
            print(f"Модель {m} недоступна для вашого ключа — пропускаю.")
    if not kept:
        gemini = sorted(n for n in available if n.startswith("gemini"))
        raise SystemExit(f"Жодна з моделей {models} недоступна. Доступні Gemini-моделі: {gemini}")
    return kept


def call_model(model: str, text: str, system_prompt: str, schema):
    """Повертає (parsed | None, сирий текст, токени входу, токени виходу) через llm()."""
    res = llm(
        prompt=f"<data>\n{text}\n</data>",
        system=system_prompt,
        provider=provider_of(model),
        model=model,
        temperature=0,
        max_tokens=250,
        schema=schema,
    )
    return res["parsed"], res["text"], res["input_tokens"], res["output_tokens"]


def call_with_fallback(text: str, models: list[str], system_prompt: str, schema, pause: float = REQUEST_PAUSE):
    """Пробує моделі по черзі; повертає (модель, parsed, raw, t_in, t_out)."""
    last_err = None
    for model in models:
        try:
            return (model, *call_model(model, text, system_prompt, schema))
        except Exception as e:  # noqa: BLE001
            last_err = e
            print(f"    ! {model} недоступна ({type(e).__name__}: {str(e)[:120]}), пробую наступну...")
            time.sleep(pause)
    raise RuntimeError(f"Усі моделі {models} недоступні: {last_err}")


def is_correct(parsed, expected: dict) -> bool:
    """Усі поля з expected мають збігатися з відповіддю моделі."""
    return all(getattr(parsed, name, None) == value for name, value in expected.items())


def format_result(r: CaseResult, expected: dict) -> str:
    if r.error:
        return f"[{r.idx}] ERROR    | {r.error}"
    if r.parsed is None:
        return f"[{r.idx}] INVALID  | Model: {r.model} | Raw text: {r.raw}"
    status = "OK" if r.correct else "MISMATCH"
    exp = " / ".join(str(v) for v in expected.values())
    got = " / ".join(str(getattr(r.parsed, k, None)) for k in expected)
    topic = getattr(r.parsed, "topic", "")
    return f"[{r.idx}] {status:8s} | Model: {r.model} | Expected (sentiment/need): {exp} | Got (sentiment/need): {got} | topic: {topic}"


def run_eval(cases, models, system_prompt, schema, pause: float = REQUEST_PAUSE, on_result=None) -> Summary:
    """Прогоняє всі кейси; on_result(result, case) викликається після кожного."""
    summary = Summary(total=len(cases))
    for idx, case in enumerate(cases, start=1):
        r = CaseResult(idx=idx)
        try:
            r.model, r.parsed, r.raw, r.tokens_in, r.tokens_out = call_with_fallback(
                case["input"], models, system_prompt, schema, pause
            )
        except RuntimeError as e:
            r.error = str(e)
        else:
            if r.parsed is not None:
                summary.valid_json += 1
                r.correct = is_correct(r.parsed, case["expected"])
                summary.correct += r.correct
            summary.tokens_in += r.tokens_in
            summary.tokens_out += r.tokens_out
            summary.cost += estimate_cost(r.model, r.tokens_in, r.tokens_out)

        summary.results.append(r)
        if on_result:
            on_result(r, case)
        time.sleep(pause)
    return summary


def print_summary(s: Summary) -> None:
    print("\n==== SUMMARY ====\n\n"
          f"Total valid response: {s.correct} / {s.total}\n"
          f"Valid JSON (schema): {s.valid_json} / {s.total}\n"
          f"Total tokens ({s.total} tests): input = {s.tokens_in}, output = {s.tokens_out}, total = {s.tokens_in + s.tokens_out}\n"
          f"Estimated cost for 1 000 runs (based on the rates of the used models): ~${s.cost_per_1000:.3f}\n")
