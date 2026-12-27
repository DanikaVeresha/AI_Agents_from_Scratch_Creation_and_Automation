from typing import Callable

from .data import ARTICLES, KEYWORDS


class Toolbox:

    def __init__(self, fail_first_read: bool = True):
        self.fail_first_read = fail_first_read
        self._reads = 0

    def search_kb(self, query: str) -> str:
        found = [f"{aid}: {ARTICLES[aid][0]}" for aid, words in KEYWORDS.items()
                 if any(w in query.lower() for w in words)]
        return "; ".join(found) or "не знайдено"

    def read_article(self, article_id: str) -> str:
        self._reads += 1
        if self.fail_first_read and self._reads == 1:
            return "ПОМИЛКА: сховище статей не відповідає"
        article = ARTICLES.get(article_id.strip().upper())
        return article[1] if article else f"ПОМИЛКА: статті {article_id} немає"

    def report_gap(self, topic: str) -> str:
        return f"Тему передано відповідальному за базу знань. Тема: {topic}"

    @property
    def registry(self) -> dict[str, Callable[[str], str]]:
        return {"search_kb": self.search_kb, "read_article": self.read_article,
                "report_gap": self.report_gap}
