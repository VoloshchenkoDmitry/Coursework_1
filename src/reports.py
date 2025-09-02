import pandas as pd
import json
import logging
from datetime import datetime, timedelta
from typing import Optional, Callable, Any
from functools import wraps

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def report_decorator(filename: Optional[str] = None) -> Callable:
    """Декоратор для записи отчетов в файл"""

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            result = func(*args, **kwargs)

            output_file = filename or f"{func.__name__}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

            try:
                if isinstance(result, pd.DataFrame):
                    result.to_json(output_file, orient='records', indent=2)
                else:
                    with open(output_file, 'w') as f:
                        json.dump(result, f, indent=2)
                logger.info(f"Отчет сохранен в файл: {output_file}")
            except Exception as e:
                logger.error(f"Ошибка сохранения отчета: {e}")

            return result

        return wrapper

    return decorator


@report_decorator()
def spending_by_category(transactions: pd.DataFrame,
                         category: str,
                         date: Optional[str] = None) -> pd.DataFrame:
    """Анализ трат по категории за последние 3 месяца"""
    date_str = date or datetime.now().strftime('%d.%m.%Y')
    end_date = datetime.strptime(date_str, '%d.%m.%Y')

    # Вычисляем дату начала периода (3 месяца назад)
    start_date = (end_date.replace(day=1) - timedelta(days=1)).replace(day=1)  # Начало предыдущего месяца
    start_date = (start_date - timedelta(days=1)).replace(day=1)  # Начало месяца 3 месяца назад

    # Фильтрация данных
    filtered = transactions[
        (transactions['Дата'] >= start_date) &
        (transactions['Дата'] <= end_date) &
        (transactions['Категория'] == category)
        ].copy()

    # Группировка по месяцам
    filtered['Месяц'] = filtered['Дата'].dt.to_period('M')
    result = filtered.groupby('Месяц')['Сумма'].sum().reset_index()
    result['Месяц'] = result['Месяц'].dt.strftime('%Y-%m')

    return result
