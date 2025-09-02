import json
import logging
from datetime import datetime
from . import utils
from . import views
from . import services
from . import reports

# Настройка логирования
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def display_financial_overview():
    """Отображение финансового обзора"""
    try:
        current_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        logger.info(f"Генерация финансового обзора на {current_date}")

        result = views.get_financial_overview(current_date)

        print("\n" + "=" * 50)
        print("ФИНАНСОВЫЙ ОБЗОР")
        print("=" * 50)
        print(f"Общие расходы: {result.get('total_spent', 0):.2f} руб.")
        print(f"Средняя транзакция: {result.get('average_transaction', 0):.2f} руб.")
        print(f"Кешбэк: {result.get('cashback', 0):.2f} руб.")

        print("\nТоп-3 категорий расходов:")
        for category in result.get('top_categories', []):
            print(f"  - {category['Категория']}: {category['Сумма']:.2f} руб.")

        print("\nТоп-3 транзакций:")
        for transaction in result.get('top_transactions', []):
            print(f"  - {transaction['Описание']}: {transaction['Сумма']:.2f} руб.")

        print("\nКурсы валют:")
        for currency, rate in result.get('currency_rates', {}).items():
            print(f"  - {currency}: {rate:.2f}")

        print("\nЦены акций:")
        for stock, price in result.get('stock_prices', {}).items():
            print(f"  - {stock}: {price:.2f} $")

    except Exception as e:
        logger.error(f"Ошибка при генерации финансового обзора: {e}")


def run_search():
    """Запуск поиска транзакций"""
    try:
        query = input("\nВведите поисковый запрос: ").strip()
        if not query:
            print("Поисковый запрос не может быть пустым")
            return

        results = views.search_transactions(query)

        print(f"\nРезультаты поиска по запросу '{query}':")
        print("=" * 50)

        if not results:
            print("Транзакции не найдены")
            return

        for transaction in results:
            print(f"Дата: {transaction['Дата'].strftime('%d.%m.%Y')}")
            print(f"Сумма: {transaction['Сумма']:.2f} руб.")
            print(f"Категория: {transaction['Категория']}")
            print(f"Описание: {transaction['Описание']}")
            print("-" * 30)

    except Exception as e:
        logger.error(f"Ошибка при поиске транзакций: {e}")


def run_phone_search():
    """Поиск транзакций с телефонными номерами"""
    try:
        results = views.search_by_phone()

        print("\nТРАНЗАКЦИИ С ТЕЛЕФОННЫМИ НОМЕРАМИ")
        print("=" * 50)

        if not results:
            print("Транзакции с телефонными номерами не найдены")
            return

        for transaction in results:
            print(f"Дата: {transaction['Дата'].strftime('%d.%m.%Y')}")
            print(f"Сумма: {transaction['Сумма']:.2f} руб.")
            print(f"Категория: {transaction['Категория']}")
            print(f"Описание: {transaction['Описание']}")
            print("-" * 30)

    except Exception as e:
        logger.error(f"Ошибка при поиске телефонных номеров: {e}")


def run_category_report():
    """Запуск отчета по категории"""
    try:
        category = input("\nВведите категорию для анализа: ").strip()
        if not category:
            print("Категория не может быть пустой")
            return

        date_input = input("Введите дату (YYYY-MM-DD HH:MM:SS) или нажмите Enter для текущей даты: ").strip()
        date = date_input if date_input else datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        df = utils.load_transactions()
        result = reports.spending_by_category(df, category, date)

        print(f"\nОТЧЕТ ПО КАТЕГОРИИ: {category}")
        print("=" * 50)

        if result.empty:
            print("Данные за указанный период не найдены")
            return

        for _, row in result.iterrows():
            print(f"{row['Месяц']}: {row['Сумма']:.2f} руб.")

    except Exception as e:
        logger.error(f"Ошибка при генерации отчета по категории: {e}")


def run_cashback_analysis():
    """Анализ выгодных категорий кешбэка"""
    try:
        year = int(input("\nВведите год для анализа: "))
        month = int(input("Введите месяц для анализа (1-12): "))

        if month < 1 or month > 12:
            print("Месяц должен быть от 1 до 12")
            return

        df = utils.load_transactions()
        transactions = df.to_dict('records')

        result = services.get_profitable_cashback_categories(year, month, transactions)

        print(f"\nВЫГОДНЫЕ КАТЕГОРИИ КЕШБЭКА ЗА {month}/{year}")
        print("=" * 50)

        if not result:
            print("Данные за указанный период не найдены")
            return

        for category, cashback_rate in result.items():
            print(f"{category}: {cashback_rate * 100:.1f}% кешбэка")

    except ValueError:
        print("Пожалуйста, введите корректные числовые значения")
    except Exception as e:
        logger.error(f"Ошибка при анализе кешбэка: {e}")


def main():
    """Главная функция приложения"""
    while True:
        print("\n" + "=" * 50)
        print("АНАЛИЗ ФИНАНСОВЫХ ОПЕРАЦИЙ")
        print("=" * 50)
        print("1. Финансовый обзор")
        print("2. Поиск транзакций")
        print("3. Поиск транзакций с телефонами")
        print("4. Отчет по категории")
        print("5. Анализ кешбэка")
        print("6. Выход")
        print("=" * 50)

        choice = input("Выберите действие (1-6): ").strip()

        if choice == "1":
            display_financial_overview()
        elif choice == "2":
            run_search()
        elif choice == "3":
            run_phone_search()
        elif choice == "4":
            run_category_report()
        elif choice == "5":
            run_cashback_analysis()
        elif choice == "6":
            print("Выход из программы...")
            break
        else:
            print("Неверный выбор. Пожалуйста, выберите от 1 до 6.")

        input("\nНажмите Enter для продолжения...")


if __name__ == "__main__":
    main()
