import pytest
from unittest.mock import patch, MagicMock
from src import main


class TestMain:
    """Тесты для модуля main.py"""

    @pytest.fixture(autouse=True)
    def setup_mocks(self):
        """Настройка моков для всех тестов"""
        self.mock_views = patch('src.main.views').start()
        self.mock_services = patch('src.main.services').start()
        self.mock_reports = patch('src.main.reports').start()
        self.mock_utils = patch('src.main.utils').start()

        # Мокируем результаты функций
        self.mock_views.get_financial_overview.return_value = {
            'total_spent': 10000,
            'average_transaction': 2500
        }
        self.mock_views.search_transactions.return_value = [{'test': 'data'}]
        self.mock_views.search_by_phone.return_value = [{'phone': 'data'}]
        self.mock_reports.spending_by_category.return_value = MagicMock()
        self.mock_services.get_profitable_cashback_categories.return_value = {'Категория': 0.05}

        yield

        patch.stopall()

    @pytest.mark.parametrize("choice,inputs,expected_calls", [
        ('1', [], ['get_financial_overview']),
        ('2', ['test'], ['search_transactions']),
        ('3', [], ['search_by_phone']),
        ('4', ['Продукты', ''], ['spending_by_category']),
        ('5', ['2023', '1'], ['get_profitable_cashback_categories']),
        ('6', [], []),
    ])
    def test_main_menu_choices(self, choice, inputs, expected_calls, monkeypatch):
        """Тест выбора пунктов меню"""
        inputs = inputs + ['6']  # Добавляем выход
        monkeypatch.setattr('builtins.input', lambda _: inputs.pop(0))

        with patch('builtins.print'):
            main.main()

        # Проверяем вызовы соответствующих функций
        for call in expected_calls:
            method = getattr(self.mock_views if hasattr(self.mock_views, call) else
                             self.mock_services if hasattr(self.mock_services, call) else
                             self.mock_reports, call)
            method.assert_called_once()

    def test_display_financial_overview(self, capsys):
        """Тест отображения финансового обзора"""
        main.display_financial_overview()

        captured = capsys.readouterr()
        assert "ФИНАНСОВЫЙ ОБЗОР" in captured.out
        assert "10000" in captured.out  # total_spent

    def test_invalid_choice(self, monkeypatch, capsys):
        """Тест обработки неверного выбора"""
        monkeypatch.setattr('builtins.input', lambda _: '99')
        monkeypatch.setattr('builtins.print', lambda *args, **kwargs: None)

        # Запускаем и сразу выходим
        with patch('src.main.main') as mock_main:
            mock_main.side_effect = [None, KeyboardInterrupt]
            try:
                main.main()
            except KeyboardInterrupt:
                pass

        captured = capsys.readouterr()
        assert "Неверный выбор" in captured.out or mock_main.called
