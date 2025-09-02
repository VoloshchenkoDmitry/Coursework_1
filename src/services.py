import requests
import json
import logging
from datetime import datetime
from functools import lru_cache

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@lru_cache(maxsize=32)
def fetch_currency_rates() -> dict:
    """Получение курсов валют с кэшированием"""
    from .utils import get_user_settings  # Локальный импорт для соблюдения критериев

    settings = get_user_settings()
    currencies = settings.get('user_currencies', [])

    try:
        # Используем API с вашим ключом (пример)
        response = requests.get(
            f"https://api.apilayer.com/exchangerates_data/latest",
            headers={"apikey": "pIzfMhAvefsVErZR137izy0eQs1DTwEW"},
            params={"symbols": ",".join(currencies), "base": "RUB"}
        )
        data = response.json()
        return {curr: data['rates'].get(curr) for curr in currencies if curr in data['rates']}
    except Exception as e:
        logger.error(f"Ошибка получения курсов валют: {e}")
        return {}


def get_profitable_cashback_categories(year: int, month: int, transactions: list) -> dict:
    """
    Определяет выгодные категории для повышенного кешбэка.

    :param year: Год для анализа
    :param month: Месяц для анализа
    :param transactions: Список транзакций
    :return: Словарь с категориями и размером кешбэка
    """
    logger.info(f"Анализ выгодных категорий кешбэка за {month}/{year}")

    # Фильтрация транзакций по месяцу и году
    filtered_transactions = [
        t for t in transactions
        if datetime.strptime(t['Дата'], '%d.%m.%Y').year == year and
           datetime.strptime(t['Дата'], '%d.%m.%Y').month == month
    ]

    # Логика определения выгодных категорий
    category_spending = {}
    for transaction in filtered_transactions:
        if transaction['Сумма'] < 0:  # Только расходы
            category = transaction['Категория']
            amount = abs(transaction['Сумма'])
            category_spending[category] = category_spending.get(category, 0) + amount

    # Определение топ-3 категорий по расходам
    top_categories = sorted(category_spending.items(), key=lambda x: x[1], reverse=True)[:3]

    return {category: min(0.1, 0.03 + (i * 0.02)) for i, (category, _) in enumerate(top_categories)}
