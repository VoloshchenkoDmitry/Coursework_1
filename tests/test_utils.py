import pytest
from unittest.mock import mock_open, patch
import pandas as pd
from datetime import datetime
from src import utils


class TestUtils:
    """Тесты для модуля utils.py"""

    def test_load_transactions(self, sample_dataframe, mock_excel_file):
        """Тест загрузки транзакций из Excel"""
        with patch('pandas.read_excel') as mock_read:
            mock_read.return_value = sample_dataframe
            result = utils.load_transactions()

            assert isinstance(result, pd.DataFrame)
            assert len(result) == 6
            assert 'Дата' in result.columns
            mock_read.assert_called_once()

    def test_get_user_settings(self, user_settings_file):
        """Тест загрузки пользовательских настроек"""
        with patch('builtins.open', mock_open(read_data='{"user_currencies": ["USD"], "user_stocks": ["AAPL"]}')):
            result = utils.get_user_settings()

            assert isinstance(result, dict)
            assert 'user_currencies' in result
            assert 'user_stocks' in result

    @pytest.mark.parametrize("test_date,expected_count", [
        ('15.01.2023', 2),  # Две транзакции в январе
        ('01.02.2023', 1),  # Одна транзакция в феврале
        ('31.03.2023', 2),  # Две транзакции в марте
    ])
    def test_filter_data_by_date(self, sample_dataframe, test_date, expected_count):
        """Параметризованный тест фильтрации по дате"""
        result = utils.filter_data_by_date(sample_dataframe, test_date)

        assert len(result) == expected_count
        assert all(result['Дата'].dt.month == datetime.strptime(test_date, '%d.%m.%Y').month)

    def test_convert_date_format(self):
        """Тест конвертации формата даты"""
        result = utils.convert_date_format('2023-01-15 10:30:00', '%Y-%m-%d %H:%M:%S', '%d.%m.%Y')
        assert result == '15.01.2023'
