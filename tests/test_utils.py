import pytest
from unittest.mock import patch, mock_open, MagicMock
import pandas as pd
from datetime import datetime
from src import utils


class TestUtils:
    """Тесты для модуля utils.py"""

    def test_load_transactions_file_not_found(self):
        """Тест загрузки транзакций при отсутствии файла"""
        with patch('os.path.exists', return_value=False):
            with patch('src.utils.logger') as mock_logger:
                result = utils.load_transactions()

                assert isinstance(result, pd.DataFrame)
                assert len(result) == 8  # Примерные данные
                mock_logger.warning.assert_called()

    def test_load_transactions_with_file(self, sample_dataframe):
        """Тест загрузки транзакций с существующим файлом"""
        with patch('os.path.exists', return_value=True):
            with patch('pandas.read_excel', return_value=sample_dataframe):
                with patch('src.utils.logger'):
                    result = utils.load_transactions()

                    assert isinstance(result, pd.DataFrame)
                    assert len(result) == 6
                    assert 'Дата' in result.columns

    def test_load_transactions_missing_columns(self):
        """Тест загрузки транзакций с отсутствующими колонками"""
        invalid_df = pd.DataFrame({'Col1': [1, 2], 'Col2': [3, 4]})

        with patch('os.path.exists', return_value=True):
            with patch('pandas.read_excel', return_value=invalid_df):
                with patch('src.utils.logger') as mock_logger:
                    result = utils.load_transactions()

                    assert isinstance(result, pd.DataFrame)
                    assert len(result) == 8  # Должен вернуть примерные данные
                    mock_logger.error.assert_called()

    def test_create_sample_data(self):
        """Тест создания примерных данных"""
        result = utils.create_sample_data()

        assert isinstance(result, pd.DataFrame)
        assert len(result) == 8
        assert all(col in result.columns for col in ['Дата', 'Сумма', 'Категория', 'Описание'])

    def test_get_user_settings_file_exists(self):
        """Тест загрузки настроек из файла"""
        test_settings = '{"user_currencies": ["USD"], "user_stocks": ["AAPL"]}'

        with patch('os.path.exists', return_value=True):
            with patch('builtins.open', mock_open(read_data=test_settings)):
                result = utils.get_user_settings()

                assert isinstance(result, dict)
                assert result['user_currencies'] == ["USD"]

    def test_get_user_settings_file_not_found(self):
        """Тест загрузки настроек при отсутствии файла"""
        with patch('os.path.exists', return_value=False):
            with patch('src.utils.logger') as mock_logger:
                result = utils.get_user_settings()

                assert isinstance(result, dict)
                assert 'user_currencies' in result
                mock_logger.warning.assert_called()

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

    def test_convert_date_format_valid(self):
        """Тест конвертации формата даты (валидная дата)"""
        result = utils.convert_date_format('2023-01-15 10:30:00', '%Y-%m-%d %H:%M:%S', '%d.%m.%Y')
        assert result == '15.01.2023'

    def test_convert_date_format_invalid(self):
        """Тест конвертации формата даты (невалидная дата)"""
        with patch('src.utils.logger') as mock_logger:
            result = utils.convert_date_format('invalid-date', '%Y-%m-%d', '%d.%m.%Y')
            assert result == 'invalid-date'
            mock_logger.error.assert_called()
