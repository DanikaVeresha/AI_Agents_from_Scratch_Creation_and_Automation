from config import MODELS, validate_keys
from evaluator import filter_available_gemini, format_result, print_summary, run_eval
from schema import ReviewResult
from task_data import SYSTEM_PROMPT, TEST_CASES


def main() -> None:
    validate_keys(MODELS)
    models = filter_available_gemini(MODELS)

    print(f"Run for 5 examples ({len(TEST_CASES)}) (available models: {' -> '.join(models)})...\n")
    summary = run_eval(
        TEST_CASES,
        models,
        SYSTEM_PROMPT,
        ReviewResult,
        on_result=lambda r, case: print(format_result(r, case["expected"])),
    )
    print_summary(summary)


if __name__ == "__main__":
    main()
