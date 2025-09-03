"""
Пакет для анализа финансовых операций.
"""

# Реэкспортируем основные функции для удобного импорта
from .utils import load_transactions, get_user_settings, filter_data_by_date, create_sample_data
from .views import get_financial_overview, search_transactions, search_by_phone
from .services import fetch_currency_rates, fetch_stock_prices, get_profitable_cashback_categories
from .reports import spending_by_category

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
