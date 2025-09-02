from flask import Flask, jsonify, request
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

@app.route('/api/finance/overview/<date>')
def finance_overview(date):
    from .views import get_financial_overview
    return jsonify(get_financial_overview(date))

@app.route('/api/search')
def search():
    from .views import search_transactions
    query = request.args.get('q', '')
    return jsonify(search_transactions(query))

@app.route('/api/search/phones')
def phone_search():
    from .views import search_by_phone
    return jsonify(search_by_phone())

if __name__ == '__main__':
    app.run(debug=True)
