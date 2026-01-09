import os
import logging
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix

# Configure logging
logging.basicConfig(level=logging.DEBUG)

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)
# Create the app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)  # needed for url_for to generate with https

# Configure the database, relative to the app instance folder
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///youth_wealth.db")
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}
# Initialize the app with the extension
db.init_app(app)

with app.app_context():
    # Import models here so their tables will be created
    import models  # noqa: F401
    db.create_all()

# Import utility modules after app creation
from utils import stock_api, news_api, recommendation_engine, learning_path

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if request.method == 'POST':
        # Save financial profile to session
        session['financial_profile'] = {
            'budget': request.form.get('budget'),
            'risk_appetite': request.form.get('risk_appetite'),
            'time_horizon': request.form.get('time_horizon'),
            'stock_type': request.form.getlist('stock_type')
        }
        
        # Save preferences to session
        session['preferences'] = {
            'sector_focus': request.form.getlist('sector_focus')
        }
        
        # Save learning style to session
        session['learning_style'] = {
            'knowledge_level': request.form.get('knowledge_level'),
            'mode': request.form.getlist('mode'),
            'topics': request.form.getlist('topics')
        }
        
        # Save market awareness settings to session
        session['market_awareness'] = {
            'sentiment_ai': request.form.get('sentiment_ai') == 'on',
            'global_events': request.form.get('global_events') == 'on'
        }
        
        return redirect(url_for('recommendations'))
    
    return render_template('profile.html')

@app.route('/recommendations')
def recommendations():
    # Check if profile exists in session
    if 'financial_profile' not in session:
        return redirect(url_for('profile'))
    
    # Get stock recommendations based on user profile
    recommended_stocks = recommendation_engine.get_stock_recommendations(
        session.get('financial_profile', {}),
        session.get('preferences', {}),
        session.get('market_awareness', {})
    )
    
    return render_template(
        'recommendations.html', 
        recommended_stocks=recommended_stocks
    )

@app.route('/learning')
def learning():
    # Check if profile exists in session
    if 'learning_style' not in session:
        return redirect(url_for('profile'))
    
    # Generate learning path based on user preferences
    learning_content = learning_path.generate_learning_path(session.get('learning_style', {}))
    
    return render_template('learning.html', learning_content=learning_content)

@app.route('/portfolio')
def portfolio():
    # Check if profile exists in session
    if 'financial_profile' not in session:
        return redirect(url_for('profile'))
    
    # Generate portfolio strategy based on user profile
    portfolio_strategy = recommendation_engine.generate_portfolio_strategy(
        session.get('financial_profile', {}),
        session.get('preferences', {})
    )
    
    return render_template('portfolio.html', portfolio_strategy=portfolio_strategy)

@app.route('/risk-management')
def risk_management():
    # Check if profile exists in session
    if 'financial_profile' not in session:
        return redirect(url_for('profile'))
    
    # Generate risk management tips based on user profile
    risk_tips = recommendation_engine.generate_risk_management_tips(
        session.get('financial_profile', {})
    )
    
    return render_template('risk_management.html', risk_tips=risk_tips)

@app.route('/api/stock_data/<symbol>')
def get_stock_data(symbol):
    """API endpoint to fetch stock data for a given symbol"""
    try:
        stock_data = stock_api.get_stock_data(symbol)
        return jsonify(stock_data)
    except Exception as e:
        logging.error(f"Error fetching stock data: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/market_sentiment')
def get_market_sentiment():
    """API endpoint to fetch market sentiment data"""
    try:
        sentiment_data = news_api.get_market_sentiment()
        return jsonify(sentiment_data)
    except Exception as e:
        logging.error(f"Error fetching market sentiment: {str(e)}")
        return jsonify({"error": str(e)}), 500
