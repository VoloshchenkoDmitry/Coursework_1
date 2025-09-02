import pytest
from unittest.mock import patch, MagicMock
from src import services


class TestServices:
    """Тесты для модуля services.py"""

    @pytest.fixture(autouse=True)
    def setup_mocks(self):
        """Настройка моков для всех тестов"""
        self.mock_utils = patch('src.services.utils').start()
        self.mock_requests = patch('src.services.requests').start()

        # Мокируем настройки пользователя
        self.mock_utils.get_user_settings.return_value = {
            'user_currencies': ['USD', 'EUR'],
            'user_stocks': ['AAPL', 'GOOGL']
        }

        yield

        patch.stopall()

    def test_fetch_currency_rates_success(self):
        """Тест успешного получения курсов валют"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'rates': {'USD': 0.011, 'EUR': 0.010, 'RUB': 1.0}
        }
        self.mock_requests.get.return_value = mock_response

        result = services.fetch_currency_rates()

        assert 'USD' in result
        assert 'EUR' in result
        assert result['USD'] == 0.011
        self.mock_requests.get.assert_called_once()

    def test_fetch_currency_rates_error(self):
        """Тест обработки ошибки при получении курсов валют"""
        self.mock_requests.get.side_effect = Exception('API error')

        result = services.fetch_currency_rates()

        assert result == {}

    def test_fetch_stock_prices_success(self):
        """Тест успешного получения цен акций"""
        mock_response = MagicMock()
        mock_response.json.return_value = [
            {'symbol': 'AAPL', 'price': 170.25},
            {'symbol': 'GOOGL', 'price': 2750.30}
        ]
        self.mock_requests.get.return_value = mock_response

        result = services.fetch_stock_prices()

        assert 'AAPL' in result
        assert 'GOOGL' in result
        assert result['AAPL'] == 170.25

    @pytest.mark.parametrize("year,month,expected_categories", [
        (2023, 1, {'Продукты': 0.05}),  # Январь 2023
        (2023, 2, {'Развлечения': 0.05}),  # Февраль 2023
    ])
    def test_get_profitable_cashback_categories(self, sample_transactions, year, month, expected_categories):
        """Тест определения выгодных категорий кешбэка"""
        result = services.get_profitable_cashback_categories(year, month, sample_transactions)

        assert isinstance(result, dict)
        # Проверяем, что возвращаются правильные категории
        for category in expected_categories:
            assert category in result

    def test_get_profitable_cashback_categories_empty(self):
        """Тест определения кешбэка для пустых данных"""
        result = services.get_profitable_cashback_categories(2023, 4, [])

        assert result == {}
