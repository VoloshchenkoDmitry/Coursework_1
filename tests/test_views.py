import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime
import pandas as pd
from src import views


class TestViews:
    """Тесты для модуля views.py"""

    def test_get_financial_overview_success(self):
        """Тест успешного получения финансового обзора"""
        # Создаем реальный DataFrame для тестирования
        test_data = {
            'Дата': pd.to_datetime(['2023-01-01', '2023-01-15', '2023-01-20']),
            'Сумма': [-5000, -3000, 10000],
            'Категория': ['Продукты', 'Продукты', 'Зарплата'],
            'Описание': ['Магазин', 'Супермаркет', 'ЗП']
        }
        test_df = pd.DataFrame(test_data)

        # Создаем моки модулей
        mock_utils = MagicMock()
        mock_services = MagicMock()

        # Настраиваем моки
        mock_utils.load_transactions.return_value = test_df
        mock_utils.filter_data_by_date.return_value = test_df
        mock_services.fetch_currency_rates.return_value = {'USD': 0.011}
        mock_services.fetch_stock_prices.return_value = {'AAPL': 170.25}

        result = views.get_financial_overview('2023-01-15 10:30:00', mock_utils, mock_services)

        assert 'total_spent' in result
        assert result['total_spent'] == 8000.0  # 5000 + 3000
        assert 'currency_rates' in result
        assert 'stock_prices' in result

    def test_get_financial_overview_empty_data(self):
        """Тест получения обзора с пустыми данными"""
        # Создаем пустой DataFrame
        empty_df = pd.DataFrame(columns=['Дата', 'Сумма', 'Категория', 'Описание'])

        mock_utils = MagicMock()
        mock_services = MagicMock()

        mock_utils.load_transactions.return_value = empty_df
        mock_utils.filter_data_by_date.return_value = empty_df

        result = views.get_financial_overview('2023-01-15 10:30:00', mock_utils, mock_services)

        assert result['total_spent'] == 0
        assert result['average_transaction'] == 0
        assert result['cashback'] == 0

    def test_search_transactions_found(self):
        """Тест поиска транзакций (найдены результаты)"""
        # Создаем реальный DataFrame для тестирования
        test_data = {
            'Дата': pd.to_datetime(['2023-01-01']),
            'Сумма': [-5000],
            'Категория': ['Продукты'],
            'Описание': ['Покупка в магазине']
        }
        test_df = pd.DataFrame(test_data)

        mock_utils = MagicMock()
        mock_utils.load_transactions.return_value = test_df

        result = views.search_transactions('продукты', mock_utils)

        assert len(result) == 1
        assert result[0]['Категория'] == 'Продукты'

    def test_search_transactions_not_found(self):
        """Тест поиска транзакций (результаты не найдены)"""
        # Создаем реальный DataFrame для тестирования
        test_data = {
            'Дата': pd.to_datetime(['2023-01-01']),
            'Сумма': [-5000],
            'Категория': ['Продукты'],
            'Описание': ['Покупка в магазине']
        }
        test_df = pd.DataFrame(test_data)

        mock_utils = MagicMock()
        mock_utils.load_transactions.return_value = test_df

        result = views.search_transactions('несуществующий', mock_utils)

        assert len(result) == 0

    def test_search_by_phone_found(self):
        """Тест поиска транзакций с телефонными номерами (найдены)"""
        # Создаем реальный DataFrame для тестирования
        test_data = {
            'Дата': pd.to_datetime(['2023-01-01']),
            'Сумма': [-7000],
            'Категория': ['Развлечения'],
            'Описание': ['Кино +7 921 123-45-67']
        }
        test_df = pd.DataFrame(test_data)

        mock_utils = MagicMock()
        mock_utils.load_transactions.return_value = test_df

        result = views.search_by_phone(mock_utils)

        assert len(result) == 1
        assert '+7' in result[0]['Описание']

    def test_search_by_phone_not_found(self):
        """Тест поиска транзакций с телефонными номерами (не найдены)"""
        # Создаем реальный DataFrame для тестирования
        test_data = {
            'Дата': pd.to_datetime(['2023-01-01']),
            'Сумма': [-5000],
            'Категория': ['Продукты'],
            'Описание': ['Без телефона']
        }
        test_df = pd.DataFrame(test_data)

        mock_utils = MagicMock()
        mock_utils.load_transactions.return_value = test_df

        result = views.search_by_phone(mock_utils)

        assert len(result) == 0
