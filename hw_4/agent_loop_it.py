"""Бонус до ДЗ 4: агент «База знань» (інструменти — заглушки).

Код розбито на пакет hw_4/agent_kb (config, data, tools, schema, prompts, llm, loop, cli).

Запуск з кореня проєкту:
  .venv/bin/python hw_4/agent_loop_it.py 1
  .venv/bin/python -m hw_4.agent_kb 1
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from agent_kb.cli import main  # noqa: E402

if __name__ == "__main__":
    main()
