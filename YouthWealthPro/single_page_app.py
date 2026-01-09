import os
import logging
from flask import Flask, render_template, request, jsonify
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix
from utils import recommendation_engine, stock_api

# Configure logging
logging.basicConfig(level=logging.DEBUG)

# Create the app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)  # needed for url_for to generate with https

# Configure database URL (not used but kept for compatibility)
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///youth_wealth.db")

@app.route('/', methods=['GET', 'POST'])
def index():
    recommendation_results = None
    
    if request.method == 'POST':
        # Get financial profile from form
        financial_profile = {
            'budget': request.form.get('budget', '₹10k'),
            'risk_appetite': request.form.get('risk_appetite', 'Medium'),
            'time_horizon': request.form.get('time_horizon', 'Medium'),
            'stock_type': request.form.getlist('stock_type') or ['Large Cap']
        }
        
        # Get sector preferences from form
        preferences = {
            'sector_focus': request.form.getlist('sector_focus') or ['Tech']
        }
        
        # Get market awareness settings
        market_awareness = {
            'sentiment_ai': request.form.get('sentiment_ai') == 'on',
            'global_events': request.form.get('global_events') == 'on'
        }
        
        # Generate recommendations
        recommendation_results = recommendation_engine.get_stock_recommendations(
            financial_profile,
            preferences,
            market_awareness
        )
        
        # Also get portfolio strategy
        portfolio_strategy = recommendation_engine.generate_portfolio_strategy(
            financial_profile,
            preferences
        )
        
        # Add portfolio strategy to recommendation results
        recommendation_results['portfolio_strategy'] = portfolio_strategy
    
    return render_template('single_page.html', recommendation_results=recommendation_results)

@app.route('/api/stock_data/<symbol>')
def get_stock_data(symbol):
    """API endpoint to fetch stock data for a given symbol"""
    try:
        stock_data = stock_api.get_stock_data(symbol)
        return jsonify(stock_data)
    except Exception as e:
        logging.error(f"Error fetching stock data: {str(e)}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)