"""
🔍 Модуль парсинга данных
"""

import logging
from typing import List, Dict

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class Parser:
    """Класс для парсинга данных с сайтов."""

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    def parse_habr_articles(self) -> List[Dict[str, str]]:
        """Парсинг статей с Хабра (демонстрация работы парсера)."""
        try:
            response = requests.get(
                "https://habr.com/ru/articles/top/",
                headers=self.HEADERS,
                timeout=10,
            )
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")
            articles = soup.select("article.tm-articles-list__item")
            results = []

            for article in articles[:10]:
                title_tag = article.select_one("h2 a.tm-title__link")
                if not title_tag:
                    continue

                title = title_tag.get_text(strip=True)
                link = "https://habr.com" + title_tag["href"]

                results.append({
                    "source": "Habr",
                    "title": title,
                    "link": link,
                    "price": "",
                })

            logger.info(f"Парсинг Habr: {len(results)} статей")
            return results

        except Exception as e:
            logger.warning(f"Ошибка парсинга Habr: {e}")
            return []

    def parse_example_data(self) -> List[Dict[str, str]]:
        """Демо-данные, если парсинг недоступен."""
        return [
            {
                "source": "Пример",
                "title": "Товар №1 — Промышленное оборудование",
                "link": "https://example.com/item1",
                "price": "150 000 ₽",
            },
            {
                "source": "Пример",
                "title": "Товар №2 — Станок фрезерный",
                "link": "https://example.com/item2",
                "price": "320 000 ₽",
            },
            {
                "source": "Пример",
                "title": "Товар №3 — Линия упаковки",
                "link": "https://example.com/item3",
                "price": "890 000 ₽",
            },
            {
                "source": "Пример",
                "title": "Товар №4 — Компрессор винтовой",
                "link": "https://example.com/item4",
                "price": "210 000 ₽",
            },
            {
                "source": "Пример",
                "title": "Товар №5 — Готовый бизнес (производство)",
                "link": "https://example.com/item5",
                "price": "1 500 000 ₽",
            },
            {
                "source": "Пример",
                "title": "Товар №6 — Дробилка щековая",
                "link": "https://example.com/item6",
                "price": "450 000 ₽",
            },
            {
                "source": "Пример",
                "title": "Товар №7 — Сушильный шкаф",
                "link": "https://example.com/item7",
                "price": "95 000 ₽",
            },
        ]

    def parse_website(self, url: str, selector: str) -> List[Dict[str, str]]:
        """Универсальный парсер для любого сайта."""
        try:
            response = requests.get(url, headers=self.HEADERS, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")
            items = soup.select(selector)
            results = []

            for item in items:
                title = item.get_text(strip=True)
                link_tag = item.select_one("a")
                link = ""
                if link_tag and link_tag.get("href"):
                    link = link_tag["href"]
                    if link.startswith("/"):
                        from urllib.parse import urlparse
                        parsed = urlparse(url)
                        link = f"{parsed.scheme}://{parsed.netloc}{link}"

                results.append({
                    "source": url,
                    "title": title[:200],
                    "link": link,
                    "price": "",
                })

            return results

        except Exception as e:
            logger.error(f"Ошибка парсинга {url}: {e}")
            return []
