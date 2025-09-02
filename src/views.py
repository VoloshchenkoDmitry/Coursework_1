import pandas as pd
import re
import json
import logging
from datetime import datetime
from typing import Dict, List, Any

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_financial_overview(date: str) -> Dict[str, Any]:
    """Генерация JSON-ответа с финансовой аналитикой"""
    try:
        from . import utils

        # Преобразование даты из формата YYYY-MM-DD HH:MM:SS в DD.MM.YYYY
        date_obj = datetime.strptime(date, '%Y-%m-%d %H:%M:%S')
        date_str = date_obj.strftime('%d.%m.%Y')

        # Загрузка и фильтрация данных
        df = utils.load_transactions()
        filtered_data = utils.filter_data_by_date(df, date_str)

        # Основные расчеты
        expenses = filtered_data[filtered_data['Сумма'] < 0]
        total_spent = -expenses['Сумма'].sum() if not expenses.empty else 0
        avg_transaction = -expenses['Сумма'].mean() if not expenses.empty else 0
        cashback = total_spent * 0.01  # Пример расчета кешбэка

        # Топ-3 категорий
        top_categories = []
        if not expenses.empty:
            top_categories = (
                expenses.groupby('Категория')['Сумма']
                .sum()
                .sort_values()
                .head(3)
                .abs()
                .reset_index()
                .rename(columns={'Сумма': 'amount'})
                .to_dict('records')
            )

        # Топ-3 транзакций
        top_transactions = []
        if not expenses.empty:
            top_transactions = (
                expenses.nsmallest(3, 'Сумма')
                .assign(amount=lambda x: -x['Сумма'])
                .rename(columns={'Описание': 'description'})
                [['description', 'amount', 'Категория']]
                .to_dict('records')
            )

        # Внешние данные
        from .services import fetch_currency_rates, fetch_stock_prices
        currency_rates = fetch_currency_rates()
        stock_prices = fetch_stock_prices()

        return {
            "total_spent": round(total_spent, 2),
            "average_transaction": round(avg_transaction, 2),
            "cashback": round(cashback, 2),
            "top_categories": top_categories,
            "top_transactions": top_transactions,
            "currency_rates": currency_rates,
            "stock_prices": stock_prices
        }

    except Exception as e:
        logger.error(f"Ошибка формирования отчета: {e}")
        return {"error": str(e)}


def search_transactions(query: str) -> List[Dict[str, Any]]:
    """Поиск транзакций по описанию или категории"""
    try:
        from . import utils

        df = utils.load_transactions()
        mask = (
                df['Описание'].str.contains(query, case=False, na=False) |
                df['Категория'].str.contains(query, case=False, na=False)
        )
        return df[mask].to_dict('records')
    except Exception as e:
        logger.error(f"Ошибка поиска: {e}")
        return []


def search_by_phone() -> List[Dict[str, Any]]:
    """Поиск транзакций с телефонными номерами"""
    try:
        from . import utils

        df = utils.load_transactions()
        phone_pattern = r'(?:\+7|8)[\s\-]?\(?\d{3}\)?[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}'
        mask = df['Описание'].apply(
            lambda x: bool(re.search(phone_pattern, str(x))) if pd.notna(x) else False
        )
        return df[mask].to_dict('records')
    except Exception as e:
        logger.error(f"Ошибка поиска телефонов: {e}")
        return []
    