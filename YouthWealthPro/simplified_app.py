import os
import logging
from flask import Flask, render_template, request, jsonify
import random

# Configure logging
logging.basicConfig(level=logging.DEBUG)

# Create the app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key")

@app.route('/', methods=['GET', 'POST'])
def index():
    results = None
    
    if request.method == 'POST':
        # Get user inputs from form
        investment_amount = request.form.get('investment_amount', '')
        age = request.form.get('age', '')
        income = request.form.get('income', '')
        risk_level = request.form.get('risk_level', '')
        investment_period = request.form.get('investment_period', '')
        preferred_sector = request.form.get('preferred_sector', '')
        
        # Generate simple recommendations
        results = generate_recommendations(
            investment_amount, 
            age, 
            income, 
            risk_level, 
            investment_period, 
            preferred_sector
        )
    
    return render_template('simplified.html', results=results)

def generate_recommendations(investment_amount, age, income, risk_level, investment_period, preferred_sector):
    """Generate investment recommendations based on user inputs"""
    
    # Convert inputs to appropriate types
    try:
        investment_amount = float(investment_amount.replace('₹', '').replace(',', ''))
    except (ValueError, AttributeError):
        investment_amount = 10000
        
    try:
        age = int(age)
    except (ValueError, TypeError):
        age = 20
        
    try:
        income = float(income.replace('₹', '').replace(',', ''))
    except (ValueError, AttributeError):
        income = 30000
    
    # Map risk level to portfolio allocation
    risk_allocations = {
        'low': {'stocks': 30, 'bonds': 45, 'fixed_deposits': 20, 'gold': 5},
        'medium': {'stocks': 60, 'bonds': 25, 'fixed_deposits': 10, 'gold': 5},
        'high': {'stocks': 80, 'bonds': 10, 'fixed_deposits': 5, 'gold': 5}
    }
    
    allocation = risk_allocations.get(risk_level.lower(), risk_allocations['medium'])
    
    # Stock recommendations by sector
    sector_stocks = {
        'technology': [
            {'symbol': 'INFY', 'name': 'Infosys Ltd', 'projected_return': 14.5},
            {'symbol': 'TCS', 'name': 'Tata Consultancy Services', 'projected_return': 12.8},
            {'symbol': 'WIPRO', 'name': 'Wipro Ltd', 'projected_return': 10.2}
        ],
        'finance': [
            {'symbol': 'HDFC', 'name': 'HDFC Bank', 'projected_return': 13.2},
            {'symbol': 'ICICI', 'name': 'ICICI Bank', 'projected_return': 12.5},
            {'symbol': 'SBI', 'name': 'State Bank of India', 'projected_return': 11.3}
        ],
        'consumer': [
            {'symbol': 'ITC', 'name': 'ITC Ltd', 'projected_return': 9.8},
            {'symbol': 'HUL', 'name': 'Hindustan Unilever', 'projected_return': 10.5},
            {'symbol': 'DABUR', 'name': 'Dabur India', 'projected_return': 8.7}
        ],
        'pharma': [
            {'symbol': 'SUNPHARMA', 'name': 'Sun Pharmaceutical', 'projected_return': 11.9},
            {'symbol': 'DRREDDY', 'name': 'Dr. Reddy\'s Laboratories', 'projected_return': 10.8},
            {'symbol': 'CIPLA', 'name': 'Cipla Ltd', 'projected_return': 9.6}
        ],
        'energy': [
            {'symbol': 'RELIANCE', 'name': 'Reliance Industries', 'projected_return': 13.7},
            {'symbol': 'BPCL', 'name': 'Bharat Petroleum', 'projected_return': 9.2},
            {'symbol': 'ONGC', 'name': 'Oil and Natural Gas Corporation', 'projected_return': 8.5}
        ]
    }
    
    # Get stocks for preferred sector
    sector = preferred_sector.lower()
    recommended_stocks = sector_stocks.get(sector, sector_stocks['technology'])
    
    # Calculate stock allocation amounts
    stock_allocation = {}
    total_stock_weight = sum(stock['projected_return'] for stock in recommended_stocks)
    
    for stock in recommended_stocks:
        weight = stock['projected_return'] / total_stock_weight
        stock_amount = (investment_amount * allocation['stocks'] / 100) * weight
        stock_allocation[stock['symbol']] = round(stock_amount, 2)
    
    # Calculate other investment amounts
    other_investments = {
        'Bonds': round(investment_amount * allocation['bonds'] / 100, 2),
        'Fixed Deposits': round(investment_amount * allocation['fixed_deposits'] / 100, 2),
        'Gold': round(investment_amount * allocation['gold'] / 100, 2)
    }
    
    # Calculate projected returns
    avg_return_rate = sum(stock['projected_return'] for stock in recommended_stocks) / len(recommended_stocks)
    years = int(investment_period) if investment_period else 5
    projected_value = investment_amount * (1 + (avg_return_rate / 100)) ** years
    
    return {
        'investment_amount': investment_amount,
        'allocation': allocation,
        'recommended_stocks': recommended_stocks,
        'stock_allocation': stock_allocation,
        'other_investments': other_investments,
        'projected_value': round(projected_value, 2),
        'years': years,
        'expected_return': round(avg_return_rate, 1)
    }

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)