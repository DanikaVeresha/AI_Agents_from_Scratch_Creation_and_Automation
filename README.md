# Hillel HW-3

## Технічний стек
| Компонент | Призначення |
|---|---|
| **Python 3.14+** | мова (див. `requires-python` у `pyproject.toml`) |
| **Poetry** (`poetry-core`) | керування залежностями та віртуальним середовищем (`pyproject.toml`, `poetry.lock`) |
| **google-genai** | клієнт Google Gemini API (провайдер за замовчуванням) |
| **openai**, **anthropic** | опційні провайдери в обгортці `llm()` |
| **pydantic v2** | схема структурованої відповіді (`ReviewResult`) та валідація JSON |
| **python-dotenv** | завантаження ключів і налаштувань із `.env` |
| **pytest** (dev) | тести (налаштовано в `pyproject.toml`, `pythonpath = ["hw_3"]`) |

## Структура репозиторію

| Файл | Призначення |
|---|---|
| `hw_3/01_hello_api.py` | Практика 1: перший виклик Gemini API + підрахунок токенів |
| `hw_3/02_batch_eval.py` | Практика 2 / ДЗ-3: точка входу — автопрогін 5 тест-кейсів, виводить результат кожного кейсу та підсумок (точність, токени, вартість) |
| `hw_3/config.py` | Завантаження `.env`, ключі, список моделей, тарифи (`PRICES`), `REQUEST_PAUSE`, визначення провайдера, валідація ключів |
| `hw_3/schema.py` | Pydantic-схема `ReviewResult` (`sentiment`, `topic`, `need`) |
| `hw_3/task_data.py` | `SYSTEM_PROMPT` і `TEST_CASES` (змінюйте під свою задачу) |
| `hw_3/evaluator.py` | Фільтр доступних Gemini-моделей, виклик із fallback, оцінка правильності, метрики, `print_summary` |
| `hw_3/llm.py` | Єдина обгортка `llm()` для Google / OpenAI / Anthropic із retry при `429` |
| `.env.example` | Шаблон змінних середовища |
| `pyproject.toml`, `poetry.lock` | Залежності та конфігурація інструментів |

## Як запустити: від клонування до `02_batch_eval.py`

### 1. Клонуйте репозиторій

```bash
git clone https://github.com/DanikaVeresha/AI_Agents_from_Scratch_Creation_and_Automation.git

```

### 2. Відкрийте IDE (PyCharm / VSCode) та безпосередньо з нього відкрийте проект

### 3. Створіть середовище та встановіть залежності

**Варіант A — Poetry:**
```bash
poetry install
```

**Варіант B — `venv` + pip** (без Poetry):

macOS / Linux:
```bash
python3 -m venv .venv
.venv/bin/python -m pip install google-genai python-dotenv pydantic openai anthropic pytest
```

### 4. Налаштуйте `.env`

```bash
cp .env.example .env          
```

Відкрийте `.env` у редакторі та вставте свої секрети **вручну**:

```env
GEMINI_API_KEY=AIza...
BASE_MODEL=gemini-4-hydrogen
FALLBACK_MODELS=gemini-3.5-flash-lite
```

| Змінна | Опис |
|---|---|
| `GEMINI_API_KEY` (або `GOOGLE_API_KEY`) | ключ Google Gemini — обов'язковий для Gemini-моделей |
| `OPENAI_API_KEY` (або `OPEN_API_KEY`) | потрібен, лише якщо серед моделей є `gpt*`/`o1`/`o3`/`o4` |
| `ANTHROPIC_API_KEY` | потрібен, лише якщо серед моделей є `claude*` |
| `BASE_MODEL` | основна модель (за замовчуванням `gemini-4-hydrogen`) |
| `FALLBACK_MODELS` | резервні моделі через кому — використовуються, якщо основна недоступна/впала |

Провайдер визначається за назвою моделі. Ключ для кожного використаного провайдера перевіряється на старті.

### 5. Запустіть скрипти

Перший виклик API (перевірка ключа, токени):

```bash
poetry run python hw_3/01_hello_api.py
# або: .venv/bin/python hw_3/01_hello_api.py   (Windows: .venv\Scripts\python.exe hw_3\01_hello_api.py)
```

**Пакетна оцінка 5 тест-кейсів (`02_batch_eval.py`):**

```bash
poetry run python hw_3/02_batch_eval.py
# або: .venv/bin/python hw_3/02_batch_eval.py   (Windows: .venv\Scripts\python.exe hw_3\02_batch_eval.py)
```

Що робить скрипт:
1. перевіряє наявність ключів (`validate_keys`);
2. відфільтровує Gemini-моделі, недоступні для вашого ключа (`filter_available_gemini`);
3. для кожного кейсу з `TEST_CASES` викликає модель із `SYSTEM_PROMPT` і вимагає відповідь за схемою `ReviewResult`, при помилці переходить до наступної fallback-моделі;
4. друкує результат кожного кейсу (очікуване vs отримане) та підсумок: точність, токени, вартість.

Демо обгортки `llm()` (опційно): `poetry run python hw_3/llm.py`.
