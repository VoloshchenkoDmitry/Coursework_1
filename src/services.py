import logging
from datetime import datetime
from functools import lru_cache
from typing import Dict, List, Any


# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@lru_cache(maxsize=32)
def fetch_currency_rates() -> Dict[str, float]:
    """Получение курсов валют с кэшированием."""
    try:
        from .utils import get_user_settings

        settings = get_user_settings()
        currencies = settings.get("user_currencies", [])

        # Пример API (замените на реальный endpoint)
        # response = requests.get(
        #     "https://api.exchangerate-api.com/v4/latest/USD",
        #     timeout=10
        # )
        # data = response.json()

        # Заглушка для демонстрации
        data = {"rates": {"USD": 0.011, "EUR": 0.010, "GBP": 0.009}}

        return {
            curr: data["rates"].get(curr, 0.0)
            for curr in currencies
            if curr in data["rates"]
        }
    except Exception as e:
        logger.error(f"Ошибка получения курсов валют: {e}")
        return {}


@lru_cache(maxsize=32)
def fetch_stock_prices() -> Dict[str, float]:
    """Получение цен акций с кэшированием."""
    try:
        from .utils import get_user_settings

        settings = get_user_settings()
        stocks = settings.get("user_stocks", [])

        # Пример API (замените на реальный endpoint)
        # response = requests.get(
        #     f"https://api.example.com/stocks",
        #     params={"symbols": ",".join(stocks)},
        #     timeout=10
        # )
        # data = response.json()

        # Заглушка для демонстрации
        data = [
            {"symbol": "AAPL", "price": 170.25},
            {"symbol": "AMZN", "price": 145.80},
            {"symbol": "GOOGL", "price": 2750.30},
            {"symbol": "MSFT", "price": 315.45},
            {"symbol": "TSLA", "price": 245.60},
        ]

        return {
            item["symbol"]: item["price"]
            for item in data
            if item["symbol"] in stocks
        }
    except Exception as e:
        logger.error(f"Ошибка получения цен акций: {e}")
        return {}


def get_profitable_cashback_categories(
    year: int, month: int, transactions: List[Dict[str, Any]]
) -> Dict[str, float]:
    """
    Определяет выгодные категории для повышенного кешбэка.

    :param year: Год для анализа
    :param month: Месяц для анализа
    :param transactions: Список транзакций
    :return: Словарь с категориями и размером кешбэка
    """
    logger.info(f"Анализ выгодных категорий кешбэка за {month}/{year}")

    try:
        # Фильтрация транзакций по месяцу и году
        filtered_transactions = [
            t
            for t in transactions
            if datetime.strptime(t["Дата"], "%d.%m.%Y").year == year
            and datetime.strptime(t["Дата"], "%d.%m.%Y").month == month
        ]

        # Логика определения выгодных категорий
        category_spending = {}
        for transaction in filtered_transactions:
            if transaction["Сумма"] < 0:  # Только расходы
                category = transaction["Категория"]
                amount = abs(transaction["Сумма"])
                category_spending[category] = category_spending.get(category, 0) + amount

        # Определение топ-3 категорий по расходам
        top_categories = sorted(
            category_spending.items(), key=lambda x: x[1], reverse=True
        )[:3]

        # Назначение повышенного кешбэка (5%, 7%, 10%)
        cashback_rates = {
            category: 0.05 + (i * 0.02)
            for i, (category, _) in enumerate(top_categories)
        }

        return cashback_rates

    except Exception as e:
        logger.error(f"Ошибка анализа кешбэка: {e}")
        return {}
