import pandas as pd
import pytest
from unittest.mock import patch, MagicMock, call
from src import main


class TestMain:
    """Тесты для модуля main.py"""

    def test_display_financial_overview(self, capsys):
        """Тест отображения финансового обзора"""
        with patch('src.main.views.get_financial_overview', return_value={
            'total_spent': 10000.0,
            'average_transaction': 2500.0,
            'cashback': 100.0,
            'top_categories': [{'Категория': 'Продукты', 'amount': 8000}],
            'top_transactions': [{'description': 'Покупка', 'amount': 5000}],
            'currency_rates': {'USD': 0.011},
            'stock_prices': {'AAPL': 170.25}
        }):
            with patch('src.main.utils') as mock_utils:
                with patch('src.main.services') as mock_services:
                    main.display_financial_overview()

                    captured = capsys.readouterr()
                    output = captured.out

                    # Проверяем что функция была вызвана
                    main.views.get_financial_overview.assert_called_once()
                    # Проверяем что вывод не пустой
                    assert len(output) > 0

    def test_run_search(self, capsys):
        """Тест запуска поиска"""
        with patch('builtins.input', return_value='test'):
            with patch('src.main.views.search_transactions', return_value=[{
                'Дата': pd.to_datetime('2023-01-01'), 'Сумма': -1000, 'Категория': 'Test', 'Описание': 'Test'
            }]):
                with patch('src.main.utils') as mock_utils:
                    main.run_search()

                    captured = capsys.readouterr()
                    output = captured.out

                    # Проверяем что функция была вызвана
                    main.views.search_transactions.assert_called_once_with('test', mock_utils)
                    # Проверяем что вывод не пустой
                    assert len(output) > 0

    def test_run_phone_search(self, capsys):
        """Тест поиска телефонных номеров"""
        with patch('src.main.views.search_by_phone', return_value=[{
            'Дата': pd.to_datetime('2023-01-01'), 'Сумма': -1000, 'Описание': 'Телефон +7 921 123-45-67'
        }]):
            with patch('src.main.utils') as mock_utils:
                main.run_phone_search()

                captured = capsys.readouterr()
                output = captured.out

                # Проверяем что функция была вызвана
                main.views.search_by_phone.assert_called_once_with(mock_utils)
                # Проверяем что вывод не пустой
                assert len(output) > 0

    def test_main_menu_exit(self, capsys):
        """Тест выхода из меню"""
        # Используем side_effect для имитации ввода '6' и выхода
        with patch('builtins.input', side_effect=['6']):
            with patch('builtins.print') as mock_print:
                # Патчим input внутри main чтобы он вернул '6' и вышел
                with patch('src.main.input', side_effect=['6']):
                    try:
                        # Запускаем main с ограничением по времени
                        main.main()
                    except SystemExit:
                        pass

                    # Проверяем что print вызывался (значит меню отображалось)
                    assert mock_print.called
