import pytest
import pandas as pd
import json
from datetime import datetime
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
def user_settings():
    """Фикстура с настройками пользователя"""
    return {
        "user_currencies": ["USD", "EUR"],
        "user_stocks": ["AAPL", "GOOGL"]
    }

@pytest.fixture(autouse=True)
def setup_env(monkeypatch):
    """Базовая настройка окружения"""
    monkeypatch.setenv('API_KEY', 'test_api_key')
