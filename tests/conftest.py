import pytest
import pandas as pd
import json
from datetime import datetime, timedelta
import os


@pytest.fixture
def sample_transactions():
    """Фикстура с тестовыми транзакциями"""
    return [
        {'Дата': '01.01.2023', 'Сумма': -5000, 'Категория': 'Продукты', 'Описание': 'Покупка в магазине'},
        {'Дата': '15.01.2023', 'Сумма': -3000, 'Категория': 'Продукты', 'Описание': 'Супермаркет'},
        {'Дата': '01.02.2023', 'Сумма': -7000, 'Категория': 'Развлечения', 'Описание': 'Кино +7 921 123-45-67'},
        {'Дата': '20.02.2023', 'Сумма': -2000, 'Категория': 'Транспорт', 'Описание': 'Такси'},
        {'Дата': '01.03.2023', 'Сумма': 10000, 'Категория': 'Зарплата', 'Описание': 'ЗП за март'},
        {'Дата': '15.03.2023', 'Сумма': -4000, 'Категория': 'Кафе', 'Описание': 'Ресторан 8-995-555-55-55'},
    ]


@pytest.fixture
def sample_dataframe(sample_transactions):
    """Фикстура с DataFrame транзакций"""
    df = pd.DataFrame(sample_transactions)
    df['Дата'] = pd.to_datetime(df['Дата'], format='%d.%m.%Y')
    return df


@pytest.fixture
def user_settings_file(tmp_path):
    """Фикстура для создания временного файла настроек"""
    settings = {
        "user_currencies": ["USD", "EUR"],
        "user_stocks": ["AAPL", "GOOGL"]
    }
    settings_path = tmp_path / "user_settings.json"
    with open(settings_path, 'w', encoding='utf-8') as f:
        json.dump(settings, f)
    return settings_path


@pytest.fixture
def mock_excel_file(tmp_path, sample_dataframe):
    """Фикстура для создания временного Excel файла"""
    excel_path = tmp_path / "operations.xlsx"
    sample_dataframe.to_excel(excel_path, index=False)
    return excel_path


@pytest.fixture(autouse=True)
def setup_env(monkeypatch, tmp_path, user_settings_file, mock_excel_file):
    """Настройка окружения для тестов"""
    monkeypatch.setenv('API_KEY', 'test_api_key')

    # Мокаем пути к файлам
    monkeypatch.setattr('src.utils.os.path.dirname', lambda x: str(tmp_path))
    monkeypatch.setattr('src.utils.os.path.join', lambda *args: str(tmp_path / args[-1]))

    # Создаем симлинки или копируем файлы
    if not os.path.exists(str(tmp_path / "user_settings.json")):
        os.symlink(user_settings_file, str(tmp_path / "user_settings.json"))
    if not os.path.exists(str(tmp_path / "operations.xlsx")):
        os.symlink(mock_excel_file, str(tmp_path / "operations.xlsx"))
