import pandas as pd
import json
import logging
from datetime import datetime, timedelta
from typing import Optional, Callable, Any
from functools import wraps

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def spending_by_category(transactions: pd.DataFrame,
                         category: str,
                         date: Optional[str] = None) -> pd.DataFrame:
    """
    Анализ трат по категории за последние три месяца.

    :param transactions: DataFrame с транзакциями
    :param category: Название категории для анализа
    :param date: Дата в формате 'YYYY-MM-DD HH:MM:SS' (опционально)
    :return: DataFrame с тратами по месяцам
    """
    try:
        # Преобразование даты
        date_obj = datetime.strptime(date, '%Y-%m-%d %H:%M:%S') if date else datetime.now()

        # Расчет дат начала и конца периода (3 месяца назад)
        end_date = date_obj
        start_date = (end_date.replace(day=1) - timedelta(days=1)).replace(day=1)  # Начало предыдущего месяца
        start_date = (start_date - timedelta(days=1)).replace(day=1)  # Начало месяца 3 месяца назад

        logger.info(
            f"Анализ трат по категории '{category}' за период {start_date.strftime('%Y-%m')} до {end_date.strftime('%Y-%m')}")

        # Фильтрация данных
        filtered = transactions[
            (transactions['Дата'] >= start_date) &
            (transactions['Дата'] <= end_date) &
            (transactions['Категория'] == category)
            ].copy()

        if filtered.empty:
            logger.warning(f"Нет данных по категории '{category}' за указанный период")
            return pd.DataFrame()

        # Группировка по месяцам
        filtered['Месяц'] = filtered['Дата'].dt.to_period('M')
        result = filtered.groupby('Месяц')['Сумма'].sum().reset_index()
        result['Месяц'] = result['Месяц'].dt.strftime('%Y-%m')
        result['Сумма'] = result['Сумма'].abs()  # Преобразование расходов в положительные числа

        # Сохранение отчета в JSON (требование задания)
        report_filename = f"spending_report_{category}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        report_data = result.to_dict('records')

        with open(report_filename, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2)

        logger.info(f"Отчет сохранен в файл: {report_filename}")

        return result

    except Exception as e:
        logger.error(f"Ошибка формирования отчета: {e}")
        return pd.DataFrame()
