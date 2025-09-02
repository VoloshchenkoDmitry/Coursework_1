import pandas as pd
import json
import os
from datetime import datetime, timedelta
from typing import Optional

def load_transactions() -> pd.DataFrame:
    """Загрузка данных из Excel-файла"""
    current_dir = os.path.dirname(__file__)
    data_path = os.path.join(current_dir, '..', 'data', 'operations.xlsx')
    df = pd.read_excel(data_path)
    df['Дата'] = pd.to_datetime(df['Дата'], format='%d.%m.%Y')
    return df

def get_user_settings() -> dict:
    """Загрузка пользовательских настроек"""
    current_dir = os.path.dirname(__file__)
    settings_path = os.path.join(current_dir, '..', 'user_settings.json')
    with open(settings_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def filter_data_by_date(df: pd.DataFrame, date: str) -> pd.DataFrame:
    """Фильтрация данных с начала месяца по указанную дату"""
    date_obj = datetime.strptime(date, '%d.%m.%Y')
    start_date = date_obj.replace(day=1)
    mask = (df['Дата'] >= start_date) & (df['Дата'] <= date_obj)
    return df.loc[mask]

def convert_date_format(date_str: str, from_format: str, to_format: str) -> str:
    """Конвертация формата даты"""
    date_obj = datetime.strptime(date_str, from_format)
    return date_obj.strftime(to_format)
