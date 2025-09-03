import pytest
from unittest.mock import patch, MagicMock
import pandas as pd
from datetime import datetime
from src import reports


class TestReports:
    """Тесты для модуля reports.py"""

    def test_spending_by_category_success(self, sample_dataframe):
        """Тест успешного формирования отчета по категории"""
        with patch('builtins.open', MagicMock()) as mock_file:
            with patch('json.dump') as mock_json:
                result = reports.spending_by_category(
                    sample_dataframe,
                    'Продукты',
                    '2023-03-15 10:30:00'
                )

                assert isinstance(result, pd.DataFrame)
                assert not result.empty
                mock_json.assert_called()
                mock_file.assert_called()

    def test_spending_by_category_empty(self, sample_dataframe):
        """Тест отчета по категории с отсутствующими данными"""
        result = reports.spending_by_category(
            sample_dataframe,
            'Несуществующая',
            '2023-03-15 10:30:00'
        )

        assert result.empty

    def test_spending_by_category_current_date(self, sample_dataframe):
        """Тест отчета по категории с текущей датой"""
        result = reports.spending_by_category(sample_dataframe, 'Продукты')
        assert isinstance(result, pd.DataFrame)

    def test_spending_by_category_error_handling(self):
        """Тест обработки ошибок в отчете по категории"""
        with patch('src.reports.logger') as mock_logger:
            result = reports.spending_by_category("not_a_dataframe", 'Продукты')
            assert result.empty
            mock_logger.error.assert_called()
