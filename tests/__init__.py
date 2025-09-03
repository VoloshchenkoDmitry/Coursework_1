"""
Пакет для анализа финансовых операций.
"""

# Реэкспортируем основные функции для удобного импорта
from src.utils import load_transactions, get_user_settings, filter_data_by_date, create_sample_data
from src.views import get_financial_overview, search_transactions, search_by_phone
from src.services import fetch_currency_rates, fetch_stock_prices, get_profitable_cashback_categories
from src.reports import spending_by_category

__all__ = [
    'load_transactions',
    'get_user_settings',
    'filter_data_by_date',
    'create_sample_data',
    'get_financial_overview',
    'search_transactions',
    'search_by_phone',
    'fetch_currency_rates',
    'fetch_stock_prices',
    'get_profitable_cashback_categories',
    'spending_by_category'
]
