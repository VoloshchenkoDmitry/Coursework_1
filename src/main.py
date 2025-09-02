from flask import Flask, jsonify, request
from .views import get_financial_overview, search_transactions, search_by_phone

app = Flask(__name__)

@app.route('/api/finance/overview/<date>')
def finance_overview(date):
    return jsonify(get_financial_overview(date))

@app.route('/api/search')
def search():
    query = request.args.get('q', '')
    return jsonify(search_transactions(query))

@app.route('/api/search/phones')
def phone_search():
    return jsonify(search_by_phone())

if __name__ == '__main__':
    app.run(debug=True)
