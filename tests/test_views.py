import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime
from src import views


class TestViews:
    """Тесты для модуля views.py"""

    @pytest.fixture(autouse=True)
    def setup_mocks(self):
        """Настройка моков для всех тестов"""
        self.mock_utils = patch('src.views.utils').start()
        self.mock_services = patch('src.views.services').start()

        # Мокируем загрузку данных
        self.sample_df = MagicMock()
        self.mock_utils.load_transactions.return_value = self.sample_df
        self.mock_utils.filter_data_by_date.return_value = self.sample_df

        # Мокируем сервисы
        self.mock_services.fetch_currency_rates.return_value = {'USD': 0.011, 'EUR': 0.010}
        self.mock_services.fetch_stock_prices.return_value = {'AAPL': 170.25, 'GOOGL': 2750.30}

        yield

        patch.stopall()

    def test_get_financial_overview_success(self):
        """Тест успешного получения финансового обзора"""
        # Настраиваем моки
        self.sample_df.empty = False
        self.sample_df.__getitem__.return_value = self.sample_df
        self.sample_df.sum.return_value = -10000
        self.sample_df.mean.return_value = -2500

        mock_expenses = MagicMock()
        mock_expenses.empty = False
        mock_expenses.groupby.return_value.sum.return_value.sort_values.return_value.head.return_value.abs.return_value.reset_index.return_value.to_dict.return_value = [
            {'Категория': 'Продукты', 'amount': 8000}
        ]
        mock_expenses.nsmallest.return_value.assign.return_value.rename.return_value.__getitem__.return_value.to_dict.return_value = [
            {'description': 'Покупка', 'amount': 5000, 'Категория': 'Продукты'}
        ]

        self.sample_df.__lt__.return_value = mock_expenses

        result = views.get_financial_overview('2023-01-15 10:30:00')

        assert 'total_spent' in result
        assert 'average_transaction' in result
        assert 'cashback' in result
        assert 'top_categories' in result
        assert 'top_transactions' in result
        assert 'currency_rates' in result
        assert 'stock_prices' in result

    def test_get_financial_overview_empty_data(self):
        """Тест получения обзора с пустыми данными"""
        self.sample_df.empty = True

        result = views.get_financial_overview('2023-01-15 10:30:00')

        assert result['total_spent'] == 0
        assert result['average_transaction'] == 0

    @pytest.mark.parametrize("query,expected_calls", [
        ('продукты', 1),
        ('кафе', 1),
        ('', 0),
    ])
    def test_search_transactions(self, query, expected_calls):
        """Тест поиска транзакций"""
        mock_result = [{'Дата': '01.01.2023', 'Сумма': -5000, 'Категория': 'Продукты'}]
        self.sample_df.to_dict.return_value = mock_result

        result = views.search_transactions(query)

        if query:
            assert len(result) == 1
        else:
            assert result == []

    def test_search_by_phone(self):
        """Тест поиска транзакций с телефонными номерами"""
        mock_result = [{'Дата': '01.02.2023', 'Сумма': -7000, 'Описание': 'Кино +7 921 123-45-67'}]
        self.sample_df.to_dict.return_value = mock_result

        result = views.search_by_phone()

        assert len(result) == 1
        assert '+7' in result[0]['Описание']
