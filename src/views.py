import pandas as pd
import re
import json
import logging
from datetime import datetime
from . import utils
from . import services

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_financial_overview(date: str) -> dict:
    """Генерация JSON-ответа с финансовой аналитикой"""
    try:
        # Загрузка и фильтрация данных
        df = utils.load_transactions()
        filtered_data = utils.filter_data_by_date(df, date)

        # Основные расчеты
        expenses = filtered_data[filtered_data['Сумма'] < 0]
        total_spent = -expenses['Сумма'].sum()
        avg_transaction = -expenses['Сумма'].mean()
        cashback = total_spent * 0.01  # Пример расчета кешбэка

        # Топ-3 категорий
        top_categories = (
            expenses.groupby('Категория')['Сумма']
            .sum()
            .sort_values()
            .head(3)
            .abs()
            .reset_index()
            .to_dict('records')
        )

        # Топ-3 транзакций
        top_transactions = (
            expenses.nsmallest(3, 'Сумма')
            .assign(Сумма=lambda x: -x['Сумма'])
            .to_dict('records')
        )

        # Внешние данные
        currency_rates = services.fetch_currency_rates()
        stock_prices = services.fetch_stock_prices()

        return {
            "total_spent": total_spent,
            "average_transaction": avg_transaction,
            "cashback": cashback,
            "top_categories": top_categories,
            "top_transactions": top_transactions,
            "currency_rates": currency_rates,
            "stock_prices": stock_prices
        }

    except Exception as e:
        logger.error(f"Ошибка формирования отчета: {e}")
        return {"error": str(e)}


def search_transactions(query: str) -> dict:
    """Поиск транзакций по описанию или категории"""
    try:
        df = utils.load_transactions()
        mask = df['Описание'].str.contains(query, case=False) | df['Категория'].str.contains(query, case=False)
        return df[mask].to_dict('records')
    except Exception as e:
        logger.error(f"Ошибка поиска: {e}")
        return {"error": str(e)}


def search_by_phone() -> dict:
    """Поиск транзакций с телефонными номерами"""
    try:
        df = utils.load_transactions()
        phone_pattern = r'(?:\+7|8)[\s\-]?\(?\d{3}\)?[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}'
        mask = df['Описание'].apply(lambda x: bool(re.search(phone_pattern, str(x))))
        return df[mask].to_dict('records')
    except Exception as e:
        logger.error(f"Ошибка поиска телефонов: {e}")
        return {"error": str(e)}
    