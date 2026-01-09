from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import json
import os
import yfinance as yf
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
import logging
from utils.stock_predictor import predict_stock_price, validate_stock_symbol
from utils.retirement_calculator import calculate_retirement_savings, get_investment_strategy
from utils.cache_manager import get_cached_data, cache_data

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS to allow frontend requests
app.secret_key = os.environ.get("SESSION_SECRET", "default_secret_key")

# ---------------------------- ROUTE FOR MAIN PAGE ----------------------------
@app.route('/')
def index():
    return render_template('index.html')

# ---------------------------- STOCK SYMBOL VALIDATION ----------------------------
@app.route('/validate_stock', methods=['GET'])
def validate_stock():
    symbol = request.args.get('symbol')
    if not symbol:
        return jsonify({"valid": False, "error": "Stock symbol is required"}), 400
    
    try:
        result = validate_stock_symbol(symbol)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error validating stock symbol: {str(e)}")
        return jsonify({"valid": False, "error": str(e)})

# ---------------------------- GET STOCK HISTORY DATA ----------------------------
@app.route('/stock_history', methods=['GET'])
def get_stock_history():
    symbol = request.args.get('symbol')
    period = request.args.get('period', '1y')
    
    if not symbol:
        return jsonify({"error": "Stock symbol is required"}), 400
    
    try:
        # Check cache first
        cache_key = f"history_{symbol}_{period}"
        cached_data = get_cached_data(cache_key)
        
        if cached_data:
            return jsonify(cached_data)
        
        # If not in cache, fetch new data
        stock = yf.Ticker(symbol)
        history = stock.history(period=period)
        
        if history.empty:
            return jsonify({"error": "No historical data available"}), 404
        
        # Prepare data for frontend charts
        dates = history.index.strftime('%Y-%m-%d').tolist()
        prices = history['Close'].round(2).tolist()
        volumes = history['Volume'].tolist()
        
        data = {
            "dates": dates,
            "prices": prices,
            "volumes": volumes
        }
        
        # Cache the data
        cache_data(cache_key, data, expire_seconds=3600)  # Cache for 1 hour
        
        return jsonify(data)
    
    except Exception as e:
        logger.error(f"Error fetching stock history: {str(e)}")
        return jsonify({"error": f"Server error: {str(e)}"}), 500

# ---------------------------- MAIN API ENDPOINT (GET METHOD) ----------------------------
@app.route('/predict', methods=['GET'])
def predict():
    try:
        # Extract and validate query parameters
        market_region = request.args.get("marketRegion")
        symbol = request.args.get("stockSymbol")
        age = request.args.get("age", type=int)
        current_savings = request.args.get("savings", type=float)
        annual_income = request.args.get("income", type=float)
        saving_rate = request.args.get("savingRate", type=float)
        retirement_age = request.args.get("retirementAge", type=int)
        risk_tolerance = request.args.get("riskTolerance")

        required_fields = [market_region, symbol, age, current_savings, annual_income, saving_rate, retirement_age, risk_tolerance]
        if any(field is None or field == "" for field in required_fields):
            return jsonify({"error": "Missing required input fields"}), 400

        if age < 10 or age > 100 or retirement_age < 10 or retirement_age > 100:
            return jsonify({"error": "Age must be between 10 and 100"}), 400

        if saving_rate < 0 or saving_rate > 100:
            return jsonify({"error": "Saving rate must be between 0 and 100"}), 400

        # Convert currency based on region
        currency = "₹" if market_region.upper() == "INDIA" else "$"

        # Check if prediction data is already cached
        cache_key = f"prediction_{symbol}_{age}_{current_savings}_{annual_income}_{saving_rate}_{retirement_age}_{risk_tolerance}"
        cached_result = get_cached_data(cache_key)
        
        if cached_result:
            logger.debug("Returning cached prediction data")
            return jsonify(cached_result)
        
        # Get prediction data
        prediction_data = predict_stock_price(symbol)
        if "error" in prediction_data:
            return jsonify({"error": prediction_data["error"]}), 400
            
        current_price = prediction_data["current_price"]
        predicted_price = prediction_data["predicted_price"]
        prediction_trend = prediction_data["trend"]
        historical_prices = prediction_data.get("historical_prices", [])
        historical_dates = prediction_data.get("historical_dates", [])
        accuracy_metrics = prediction_data.get("accuracy_metrics", {})
        confidence_score = prediction_data.get("confidence_score", 0)

        # Add accuracy interpretation
        prediction_quality = "High" if confidence_score >= 70 else ("Medium" if confidence_score >= 50 else "Low")
        accuracy_advice = ""
        if prediction_quality == "High":
            accuracy_advice = "The model shows strong predictive performance. Predictions can be considered reliable."
        elif prediction_quality == "Medium":
            accuracy_advice = "The model shows moderate predictive performance. Consider predictions as general guidance."
        else:
            accuracy_advice = "The model shows lower predictive performance. Use predictions with caution and consider other factors."

        # Calculate retirement savings with risk tolerance
        savings_data = calculate_retirement_savings(
            current_savings, 
            annual_income, 
            saving_rate, 
            age, 
            retirement_age,
            risk_tolerance
        )
        
        projected_savings = savings_data["projected_savings"]
        estimated_income = savings_data["monthly_income"]
        yearly_projections = savings_data["yearly_projections"]
        final_portfolio = savings_data["final_portfolio"]
        expected_returns = savings_data["expected_annual_returns"]
        withdrawal_rate = savings_data["withdrawal_rate"]
        portfolio_allocation = savings_data["portfolio_allocation"]
        
        # Get detailed investment strategy
        investment_strategy = get_investment_strategy(risk_tolerance)
        
        # Generate stock recommendations based on risk tolerance and Indian market
        stock_recommendations = []
        if risk_tolerance == "High":
            stock_recommendations = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "BHARTIARTL.NS"]
        elif risk_tolerance == "Medium":
            stock_recommendations = ["HINDUNILVR.NS", "ITC.NS", "MARUTI.NS", "KOTAKBANK.NS", "ASIANPAINT.NS"]
        else:  # Low risk
            stock_recommendations = ["NESTLEIND.NS", "POWERGRID.NS", "NTPC.NS", "COALINDIA.NS", "HDFCLIFE.NS"]
            
        # Custom advice based on user inputs and prediction
        if prediction_trend == "up":
            investment_advice = f"The predicted trend for {symbol} is upward. Consider gradually increasing your position while maintaining your {risk_tolerance.lower()} risk portfolio allocation."
        elif prediction_trend == "down":
            investment_advice = f"The predicted trend for {symbol} is downward. Consider rebalancing your portfolio according to your {risk_tolerance.lower()} risk strategy and diversifying to reduce risk."
        else:
            investment_advice = f"The predicted trend for {symbol} is stable. Maintain your {risk_tolerance.lower()} risk investment strategy and regular portfolio rebalancing."
            
        if retirement_age - age < 10:
            investment_advice += f" With {retirement_age - age} years to retirement, focus on capital preservation with a {withdrawal_rate}% safe withdrawal rate."
        elif retirement_age - age > 30:
            investment_advice += f" With {retirement_age - age} years to retirement, you can follow the suggested {risk_tolerance.lower()} risk allocation while regularly reviewing and rebalancing."
            
        # Calculate expected retirement stock value (simplified)
        years_to_retirement = retirement_age - age
        expected_annual_growth = 0.10 if risk_tolerance == "High" else (0.07 if risk_tolerance == "Medium" else 0.04)
        expected_stock_value = current_price * ((1 + expected_annual_growth) ** years_to_retirement)
        
        # Response
        response = {
            "savings": f"{currency}{projected_savings:,.2f}",
            "raw_savings": projected_savings,
            "monthlyIncome": f"{currency}{estimated_income:,.2f}",
            "raw_monthly_income": estimated_income,
            "currentPrice": f"{currency}{current_price:,.2f}",
            "raw_current_price": current_price,
            "predictedPrice": f"{currency}{predicted_price:,.2f}",
            "raw_predicted_price": predicted_price,
            "expectedStockValueAtRetirement": f"{currency}{round(expected_stock_value, 2):,.2f}",
            "raw_expected_stock_value": round(expected_stock_value, 2),
            "portfolio": investment_strategy,
            "investmentAdvice": investment_advice,
            "suggestedStocks": stock_recommendations,
            "trend": prediction_trend,
            "yearlyProjections": yearly_projections,
            "historicalPrices": historical_prices,
            "historicalDates": historical_dates,
            "modelAccuracy": {
                "metrics": accuracy_metrics,
                "confidenceScore": confidence_score,
                "predictionQuality": prediction_quality,
                "accuracyAdvice": accuracy_advice
            },
            "portfolioDetails": {
                "currentAllocation": portfolio_allocation,
                "expectedAnnualReturns": expected_returns,
                "safeWithdrawalRate": withdrawal_rate,
                "finalPortfolioValue": final_portfolio
            }
        }
        
        # Cache the results
        cache_data(cache_key, response, expire_seconds=300)  # Cache for 5 minutes
        
        return jsonify(response)

    except Exception as e:
        logger.error(f"Error processing prediction: {str(e)}")
        return jsonify({"error": f"Server error: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8001, debug=True)
