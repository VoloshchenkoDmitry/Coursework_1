import logging
from colorama import init, Fore, Back, Style

# Инициализация colorama для цветного вывода в Windows
init(autoreset=True)

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Импортируем все модули напрямую
import src.utils as utils
import src.views as views
import src.services as services
import src.reports as reports


class ConsoleFormatter:
    """Класс для форматирования вывода в консоль с иконками"""

    # Emoji иконки
    ICONS = {
        'success': '✅',
        'error': '❌',
        'warning': '⚠️',
        'info': 'ℹ️',
        'money': '💰',
        'chart': '📊',
        'search': '🔍',
        'phone': '📱',
        'category': '📁',
        'cashback': '💳',
        'exit': '🚪',
        'arrow': '➡️',
        'check': '✔️',
        'cross': '✖️',
        'star': '⭐',
        'fire': '🔥',
        'trophy': '🏆',
        'clock': '⏰',
        'calendar': '📅',
        'bank': '🏦',
        'card': '💳',
        'up': '📈',
        'down': '📉'
    }

    # Цветовые стили
    STYLES = {
        'header': Fore.CYAN + Style.BRIGHT,
        'success': Fore.GREEN + Style.BRIGHT,
        'error': Fore.RED + Style.BRIGHT,
        'warning': Fore.YELLOW + Style.BRIGHT,
        'info': Fore.BLUE + Style.BRIGHT,
        'money': Fore.GREEN + Style.BRIGHT,
        'highlight': Fore.MAGENTA + Style.BRIGHT,
        'normal': Fore.WHITE + Style.NORMAL,
        'dim': Fore.LIGHTBLACK_EX + Style.DIM
    }

    @staticmethod
    def print_header(text):
        """Вывод заголовка"""
        print(f"\n{ConsoleFormatter.STYLES['header']}{'=' * 60}")
        print(f"{ConsoleFormatter.ICONS['bank']}  {text}")
        print(f"{'=' * 60}{Style.RESET_ALL}")

    @staticmethod
    def print_section(text, icon='info'):
        """Вывод раздела"""
        print(f"\n{ConsoleFormatter.STYLES['info']}{ConsoleFormatter.ICONS[icon]}  {text}:")
        print(f"{'-' * 40}{Style.RESET_ALL}")

    @staticmethod
    def print_success(text):
        """Вывод успешного сообщения"""
        print(f"{ConsoleFormatter.STYLES['success']}{ConsoleFormatter.ICONS['success']} {text}")

    @staticmethod
    def print_error(text):
        """Вывод сообщения об ошибке"""
        print(f"{ConsoleFormatter.STYLES['error']}{ConsoleFormatter.ICONS['error']} {text}")

    @staticmethod
    def print_warning(text):
        """Вывод предупреждения"""
        print(f"{ConsoleFormatter.STYLES['warning']}{ConsoleFormatter.ICONS['warning']} {text}")

    @staticmethod
    def print_item(icon, text, value=None, color='normal'):
        """Вывод элемента с иконкой"""
        if value is not None:
            print(
                f"{ConsoleFormatter.STYLES[color]}{ConsoleFormatter.ICONS[icon]}  {text}: {Fore.YELLOW}{value}{Style.RESET_ALL}")
        else:
            print(f"{ConsoleFormatter.STYLES[color]}{ConsoleFormatter.ICONS[icon]}  {text}")

    @staticmethod
    def print_money(amount):
        """Вывод денежной суммы"""
        color = 'success' if amount >= 0 else 'error'
        icon = 'up' if amount >= 0 else 'down'
        return f"{ConsoleFormatter.STYLES[color]}{ConsoleFormatter.ICONS[icon]} {amount:,.2f} руб.{Style.RESET_ALL}"


def display_financial_overview():
    """Отображение финансового обзора с иконками"""
    try:
        current_date = "2023-03-15 10:30:00"
        logger.info(f"Генерация финансового обзора на {current_date}")

        result = views.get_financial_overview(current_date, utils, services)

        ConsoleFormatter.print_header("ФИНАНСОВЫЙ ОБЗОР")

        # Основные показатели
        ConsoleFormatter.print_section("Основные показатели", 'chart')
        ConsoleFormatter.print_item('money', 'Общие расходы',
                                    ConsoleFormatter.print_money(-result.get('total_spent', 0)))
        ConsoleFormatter.print_item('chart', 'Средняя транзакция',
                                    ConsoleFormatter.print_money(-result.get('average_transaction', 0)))
        ConsoleFormatter.print_item('cashback', 'Кешбэк', ConsoleFormatter.print_money(result.get('cashback', 0)))

        # Топ категорий
        ConsoleFormatter.print_section("Топ-3 категорий расходов", 'trophy')
        for i, category in enumerate(result.get('top_categories', [])):
            icon = 'fire' if i == 0 else 'star' if i == 1 else 'check'
            ConsoleFormatter.print_item(icon,
                                        f"{category['Категория']}",
                                        ConsoleFormatter.print_money(-category['amount']),
                                        'highlight' if i == 0 else 'info')

        # Топ транзакций
        ConsoleFormatter.print_section("Топ-3 транзакций", 'star')
        for i, transaction in enumerate(result.get('top_transactions', [])):
            ConsoleFormatter.print_item('card' if i == 0 else 'money',
                                        f"{transaction['description']}",
                                        ConsoleFormatter.print_money(-transaction['amount']))

        # Курсы валют
        ConsoleFormatter.print_section("Курсы валют", 'bank')
        for currency, rate in result.get('currency_rates', {}).items():
            ConsoleFormatter.print_item('money', f"{currency}/RUB", f"{rate:.4f}")

        # Цены акций
        ConsoleFormatter.print_section("Цены акций", 'up')
        for stock, price in result.get('stock_prices', {}).items():
            ConsoleFormatter.print_item('chart', f"{stock}", f"{price:.2f} $")

    except Exception as e:
        ConsoleFormatter.print_error(f"Ошибка при генерации финансового обзора: {e}")


def run_search():
    """Запуск поиска транзакций с иконками"""
    try:
        query = input(
            f"\n{ConsoleFormatter.STYLES['info']}{ConsoleFormatter.ICONS['search']} Введите поисковый запрос: {Style.RESET_ALL}").strip()
        if not query:
            ConsoleFormatter.print_warning("Поисковый запрос не может быть пустым")
            return

        results = views.search_transactions(query, utils)

        ConsoleFormatter.print_section(f"Результаты поиска по запросу '{query}'", 'search')

        if not results:
            ConsoleFormatter.print_warning("Транзакции не найдены")
            return

        for i, transaction in enumerate(results, 1):
            ConsoleFormatter.print_item('check' if transaction['Сумма'] < 0 else 'cross',
                                        f"Транзакция #{i}",
                                        color='info')
            ConsoleFormatter.print_item('calendar', 'Дата', transaction['Дата'].strftime('%d.%m.%Y'), 'dim')
            ConsoleFormatter.print_item('money', 'Сумма', ConsoleFormatter.print_money(transaction['Сумма']))
            ConsoleFormatter.print_item('category', 'Категория', transaction['Категория'], 'dim')
            ConsoleFormatter.print_item('info', 'Описание', transaction['Описание'], 'normal')
            print()  # Пустая строка между транзакциями

    except Exception as e:
        ConsoleFormatter.print_error(f"Ошибка при поиске транзакций: {e}")


def run_phone_search():
    """Поиск транзакций с телефонными номерами с иконками"""
    try:
        results = views.search_by_phone(utils)

        ConsoleFormatter.print_header("ТРАНЗАКЦИИ С ТЕЛЕФОННЫМИ НОМЕРАМИ")

        if not results:
            ConsoleFormatter.print_warning("Транзакции с телефонными номерами не найдены")
            return

        for i, transaction in enumerate(results, 1):
            ConsoleFormatter.print_item('phone', f"Транзакция с телефоном #{i}", color='highlight')
            ConsoleFormatter.print_item('calendar', 'Дата', transaction['Дата'].strftime('%d.%m.%Y'), 'dim')
            ConsoleFormatter.print_item('money', 'Сумма', ConsoleFormatter.print_money(transaction['Сумма']))
            ConsoleFormatter.print_item('category', 'Категория', transaction['Категория'], 'dim')

            # Подсветка телефонного номера
            import re
            phone_pattern = r'(\+7|8)[\s\-]?\(?\d{3}\)?[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}'
            description = transaction['Описание']
            phones = re.findall(phone_pattern, description)

            for phone in phones:
                description = description.replace(phone, f"{Fore.RED}{Style.BRIGHT}{phone}{Style.RESET_ALL}")

            ConsoleFormatter.print_item('info', 'Описание', description, 'normal')
            print()

    except Exception as e:
        ConsoleFormatter.print_error(f"Ошибка при поиске телефонных номеров: {e}")


def run_category_report():
    """Отчет по категории с иконками"""
    try:
        category = input(
            f"\n{ConsoleFormatter.STYLES['info']}{ConsoleFormatter.ICONS['category']} Введите категорию для анализа: {Style.RESET_ALL}").strip()
        if not category:
            ConsoleFormatter.print_warning("Категория не может быть пустой")
            return

        date_input = input(
            f"{ConsoleFormatter.STYLES['dim']}{ConsoleFormatter.ICONS['calendar']} Введите дату (YYYY-MM-DD HH:MM:SS) или нажмите Enter для текущей даты: {Style.RESET_ALL}").strip()
        date = date_input if date_input else "2023-03-15 10:30:00"

        df = utils.load_transactions()
        result = reports.spending_by_category(df, category, date)

        ConsoleFormatter.print_header(f"ОТЧЕТ ПО КАТЕГОРИИ: {category.upper()}")

        if result.empty:
            ConsoleFormatter.print_warning("Данные за указанный период не найдены")
            return

        total = result['Сумма'].sum()
        ConsoleFormatter.print_item('money', 'Общие траты за период', ConsoleFormatter.print_money(-total), 'highlight')

        for _, row in result.iterrows():
            ConsoleFormatter.print_item('calendar', row['Месяц'], ConsoleFormatter.print_money(-row['Сумма']))

    except Exception as e:
        ConsoleFormatter.print_error(f"Ошибка при генерации отчета по категории: {e}")


def run_cashback_analysis():
    """Анализ кешбэка с иконками"""
    try:
        year = input(
            f"\n{ConsoleFormatter.STYLES['info']}{ConsoleFormatter.ICONS['calendar']} Введите год для анализа: {Style.RESET_ALL}").strip()
        month = input(
            f"{ConsoleFormatter.STYLES['info']}{ConsoleFormatter.ICONS['calendar']} Введите месяц для анализа (1-12): {Style.RESET_ALL}").strip()

        if not year.isdigit() or not month.isdigit():
            ConsoleFormatter.print_warning("Год и месяц должны быть числами")
            return

        year = int(year)
        month = int(month)

        if month < 1 or month > 12:
            ConsoleFormatter.print_warning("Месяц должен быть от 1 до 12")
            return

        df = utils.load_transactions()
        transactions = df.to_dict('records')

        result = services.get_profitable_cashback_categories(year, month, transactions)

        ConsoleFormatter.print_header(f"ВЫГОДНЫЕ КАТЕГОРИИ КЕШБЭка ЗА {month:02d}/{year}")

        if not result:
            ConsoleFormatter.print_warning("Данные за указанный период не найдены")
            return

        for i, (category, cashback_rate) in enumerate(result.items(), 1):
            icon = 'fire' if i == 1 else 'star' if i == 2 else 'check'
            color = 'highlight' if i == 1 else 'success' if i == 2 else 'info'
            ConsoleFormatter.print_item(icon,
                                        category,
                                        f"{cashback_rate * 100:.1f}% кешбэка {ConsoleFormatter.ICONS['cashback']}",
                                        color)

    except ValueError:
        ConsoleFormatter.print_warning("Пожалуйста, введите корректные числовые значения")
    except Exception as e:
        ConsoleFormatter.print_error(f"Ошибка при анализе кешбэка: {e}")


def main():
    """Главная функция приложения с красивым меню"""
    ConsoleFormatter.print_header("АНАЛИЗ ФИНАНСОВЫХ ОПЕРАЦИЙ")

    while True:
        print(f"\n{ConsoleFormatter.STYLES['header']}{ConsoleFormatter.ICONS['bank']}  ГЛАВНОЕ МЕНЮ:")
        print(f"{ConsoleFormatter.STYLES['normal']}{'─' * 40}")

        menu_items = [
            (f"{ConsoleFormatter.ICONS['chart']}  Финансовый обзор", '1'),
            (f"{ConsoleFormatter.ICONS['search']}  Поиск транзакций", '2'),
            (f"{ConsoleFormatter.ICONS['phone']}  Поиск транзакций с телефонами", '3'),
            (f"{ConsoleFormatter.ICONS['category']}  Отчет по категории", '4'),
            (f"{ConsoleFormatter.ICONS['cashback']}  Анализ кешбэка", '5'),
            (f"{ConsoleFormatter.ICONS['exit']}  Выход", '6')
        ]

        for text, key in menu_items:
            print(f"{ConsoleFormatter.STYLES['info']}{key}. {text}")

        print(f"{ConsoleFormatter.STYLES['normal']}{'─' * 40}")

        choice = input(
            f"{ConsoleFormatter.STYLES['highlight']}{ConsoleFormatter.ICONS['arrow']} Выберите действие (1-6): {Style.RESET_ALL}").strip()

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
            ConsoleFormatter.print_success("Выход из программы...")
            break
        else:
            ConsoleFormatter.print_warning("Неверный выбор. Пожалуйста, выберите от 1 до 6.")

        input(
            f"\n{ConsoleFormatter.STYLES['dim']}{ConsoleFormatter.ICONS['arrow']} Нажмите Enter для продолжения...{Style.RESET_ALL}")


if __name__ == "__main__":
    main()
