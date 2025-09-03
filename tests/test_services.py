import pytest
from unittest.mock import patch, MagicMock
from src import services


class TestServices:
    """Тесты для модуля services.py"""

    def test_fetch_currency_rates_success(self):
        """Тест успешного получения курсов валют"""
        mock_utils = MagicMock()
        mock_utils.get_user_settings.return_value = {
            'user_currencies': ['USD', 'EUR']
        }

        result = services.fetch_currency_rates(mock_utils)

        assert 'USD' in result
        assert result['USD'] == 0.011
        assert 'EUR' in result
        assert result['EUR'] == 0.010

    def test_fetch_currency_rates_error(self):
        """Тест обработки ошибки при получении курсов валют"""
        mock_utils = MagicMock()
        mock_utils.get_user_settings.side_effect = Exception('API error')

        with patch('src.services.logger') as mock_logger:
            result = services.fetch_currency_rates(mock_utils)

            assert result == {}
            mock_logger.error.assert_called()

    def test_fetch_stock_prices_success(self):
        """Тест успешного получения цен акций"""
        mock_utils = MagicMock()
        mock_utils.get_user_settings.return_value = {
            'user_stocks': ['AAPL', 'GOOGL']
        }

        result = services.fetch_stock_prices(mock_utils)

        assert 'AAPL' in result
        assert result['AAPL'] == 170.25
        assert 'GOOGL' in result
        assert result['GOOGL'] == 2750.30

    def test_fetch_stock_prices_error(self):
        """Тест обработки ошибки при получении цен акций"""
        mock_utils = MagicMock()
        mock_utils.get_user_settings.side_effect = Exception('API error')

        with patch('src.services.logger') as mock_logger:
            result = services.fetch_stock_prices(mock_utils)

            assert result == {}
            mock_logger.error.assert_called()

    @pytest.mark.parametrize("year,month,expected_categories", [
        (2023, 1, ['Продукты']),  # Январь 2023
        (2023, 2, ['Развлечения']),  # Февраль 2023
    ])
    def test_get_profitable_cashback_categories(self, sample_transactions, year, month, expected_categories):
        """Тест определения выгодных категорий кешбэка"""
        result = services.get_profitable_cashback_categories(year, month, sample_transactions)

        assert isinstance(result, dict)
        for category in expected_categories:
            assert category in result

    def test_get_profitable_cashback_categories_empty(self):
        """Тест определения кешбэка для пустых данных"""
        result = services.get_profitable_cashback_categories(2023, 4, [])
        assert result == {}

    def test_get_profitable_cashback_categories_error(self):
        """Тест обработки ошибок при анализе кешбэка"""
        with patch('src.services.logger') as mock_logger:
            result = services.get_profitable_cashback_categories(2023, 1, "invalid_data")
            assert result == {}
            mock_logger.error.assert_called()
