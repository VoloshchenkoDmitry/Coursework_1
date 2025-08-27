import requests
import logging
from functools import lru_cache
from .utils import get_user_settings

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@lru_cache(maxsize=32)
def fetch_currency_rates() -> dict:
    """Получение курсов валют с кэшированием"""
    settings = get_user_settings()
    currencies = settings.get('user_currencies', [])

    try:
        response = requests.get(f"https://api.exchangerate-api.com/v4/latest/USD")
        data = response.json()
        return {curr: data['rates'].get(curr) for curr in currencies if curr in data['rates']}
    except Exception as e:
        logger.error(f"Ошибка получения курсов валют: {e}")
        return {}


@lru_cache(maxsize=32)
def fetch_stock_prices() -> dict:
    """Получение цен акций с кэшированием"""
    settings = get_user_settings()
    stocks = settings.get('user_stocks', [])

    try:
        response = requests.get("https://financialmodelingprep.com/api/v3/quote/" + ",".join(stocks))
        return {item['symbol']: item['price'] for item in response.json()}
    except Exception as e:
        logger.error(f"Ошибка получения цен акций: {e}")
        return {}
