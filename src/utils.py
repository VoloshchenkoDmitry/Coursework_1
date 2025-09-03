import pandas as pd
import json
import os
from datetime import datetime, timedelta
from typing import Optional
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_transactions() -> pd.DataFrame:
    """Загрузка данных из Excel-файла"""
    try:
        current_dir = os.path.dirname(__file__)
        data_path = os.path.join(current_dir, '..', 'data', 'operations.xlsx')

        # Проверяем существование файла
        if not os.path.exists(data_path):
            logger.warning(f"Файл {data_path} не найден. Создаем пример данных для тестирования.")
            return create_sample_data()

        df = pd.read_excel(data_path)

        # Проверяем наличие необходимых колонок
        required_columns = ['Дата', 'Сумма', 'Категория', 'Описание']
        for col in required_columns:
            if col not in df.columns:
                logger.error(f"Отсутствует обязательная колонка: {col}")
                return create_sample_data()

        # Преобразуем дату
        df['Дата'] = pd.to_datetime(df['Дата'], format='%d.%m.%Y', errors='coerce')

        # Проверяем успешность преобразования даты
        if df['Дата'].isnull().any():
            logger.warning("Некоторые даты не удалось преобразовать. Проверьте формат данных.")

        return df

    except Exception as e:
        logger.error(f"Ошибка загрузки данных: {e}. Создаем пример данных.")
        return create_sample_data()


def create_sample_data() -> pd.DataFrame:
    """Создание примерных данных для тестирования"""
    sample_data = {
        'Дата': [
            '01.01.2023', '15.01.2023', '01.02.2023', '20.02.2023',
            '01.03.2023', '15.03.2023', '01.04.2023', '15.04.2023'
        ],
        'Сумма': [-5000, -3000, -7000, -2000, 10000, -4000, -1500, -2500],
        'Категория': [
            'Продукты', 'Продукты', 'Развлечения', 'Транспорт',
            'Зарплата', 'Кафе', 'Транспорт', 'Продукты'
        ],
        'Описание': [
            'Покупка в магазине',
            'Супермаркет',
            'Кино +7 921 123-45-67',
            'Такси',
            'ЗП за март',
            'Ресторан 8-995-555-55-55',
            'Метро',
            'Продуктовый магазин'
        ]
    }

    df = pd.DataFrame(sample_data)
    df['Дата'] = pd.to_datetime(df['Дата'], format='%d.%m.%Y')
    return df


def get_user_settings() -> dict:
    """Загрузка пользовательских настроек"""
    try:
        current_dir = os.path.dirname(__file__)
        settings_path = os.path.join(current_dir, '..', 'user_settings.json')

        if not os.path.exists(settings_path):
            logger.warning("Файл настроек не найден. Используются настройки по умолчанию.")
            return {
                "user_currencies": ["USD", "EUR"],
                "user_stocks": ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"]
            }

        with open(settings_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    except Exception as e:
        logger.error(f"Ошибка загрузки настроек: {e}")
        return {
            "user_currencies": ["USD", "EUR"],
            "user_stocks": ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"]
        }


def filter_data_by_date(df: pd.DataFrame, date: str) -> pd.DataFrame:
    """Фильтрация данных с начала месяца по указанную дату"""
    try:
        date_obj = datetime.strptime(date, '%d.%m.%Y')
        start_date = date_obj.replace(day=1)
        mask = (df['Дата'] >= start_date) & (df['Дата'] <= date_obj)
        return df.loc[mask]
    except Exception as e:
        logger.error(f"Ошибка фильтрации данных: {e}")
        return df


def convert_date_format(date_str: str, from_format: str, to_format: str) -> str:
    """Конвертация формата даты"""
    try:
        date_obj = datetime.strptime(date_str, from_format)
        return date_obj.strftime(to_format)
    except Exception as e:
        logger.error(f"Ошибка конвертации даты: {e}")
        return date_str
