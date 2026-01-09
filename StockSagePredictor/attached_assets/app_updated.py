#1. First code with numpy--------------->


from flask import Flask, request, jsonify
from flask_cors import CORS
import yfinance as yf
import numpy as np

app = Flask(__name__)
CORS(app)  # Enable CORS to allow frontend requests

# ---------------------------- STOCK SYMBOL VALIDATION ----------------------------
@app.route('/validate_stock', methods=['GET'])
def validate_stock():
    symbol = request.args.get('symbol')
    if not symbol:
        return jsonify({"valid": False, "error": "Stock symbol is required"}), 400
    
    try:
        stock = yf.Ticker(symbol)
        if stock.info.get("regularMarketPrice") is None:
            return jsonify({"valid": False})
        return jsonify({"valid": True})
    except Exception as e:
        return jsonify({"valid": False, "error": str(e)})

# ---------------------------- FETCH STOCK PRICE ----------------------------
def get_stock_price(symbol):
    try:
        stock = yf.Ticker(symbol)
        history = stock.history(period="1d")
        if history.empty:
            return None
        return round(float(history["Close"].iloc[-1]), 2)
    except Exception:
        return None

# ---------------------------- STOCK PRICE PREDICTION ----------------------------
def predict_stock_price(symbol):
    current_price = get_stock_price(symbol)
    if current_price is None:
        return None
    growth_factor = np.random.uniform(0.95, 1.10)  # Simulating a prediction with ±5-10% variation
    return round(current_price * growth_factor, 2)

# ---------------------------- RETIREMENT SAVINGS PROJECTION ----------------------------
def calculate_retirement_savings(current_savings, annual_income, saving_rate, age, retirement_age):
    years_to_retirement = retirement_age - age
    annual_savings = (saving_rate / 100) * annual_income
    interest_rate = 0.06  # Assuming a 6% annual return

    projected_savings = current_savings
    for _ in range(years_to_retirement):
        projected_savings = (projected_savings + annual_savings) * (1 + interest_rate)

    estimated_monthly_income = projected_savings * 0.04 / 12  # Assuming 4% withdrawal rule
    return round(projected_savings, 2), round(estimated_monthly_income, 2)

# ---------------------------- INVESTMENT STRATEGY ----------------------------
def get_investment_strategy(risk_tolerance):
    strategies = {
        "High": "Invest more in stocks (80% stocks, 20% bonds).",
        "Medium": "Balanced portfolio (60% stocks, 40% bonds).",
        "Low": "Conservative approach (30% stocks, 70% bonds)."
    }
    return strategies.get(risk_tolerance, "Unknown risk level")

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

        # Fetch real-time stock price
        current_price = get_stock_price(symbol)
        if current_price is None:
            return jsonify({"error": "Stock data unavailable"}), 400

        # Predict future stock price
        predicted_price = predict_stock_price(symbol)

        # Calculate retirement savings
        projected_savings, estimated_income = calculate_retirement_savings(
            current_savings, annual_income, saving_rate, age, retirement_age
        )

        # Get investment strategy
        investment_strategy = get_investment_strategy(risk_tolerance)

        # Response
        response = {
            "savings": f"{currency}{projected_savings}",
            "monthlyIncome": f"{currency}{estimated_income}",
            "currentPrice": f"{currency}{current_price}",
            "predictedPrice": f"{currency}{predicted_price}",
            "portfolio": investment_strategy,
            "suggestedStocks": ["AAPL", "TSLA", "AMZN"] if risk_tolerance == "High" else ["GOOGL", "MSFT", "BRK.B"]
        }

        return jsonify(response)

    except Exception as e:
        return jsonify({"error": f"Server error: {str(e)}"}), 500


# ---------------------------- RUN APP ----------------------------
if __name__ == '__main__':
    app.run(debug=True)




















# 2. Second code with numpy, pandas, sklearn, LinearRegression--------------->

# from flask import Flask, request, jsonify
# from flask_cors import CORS
# import yfinance as yf
# import numpy as np
# import pandas as pd
# from sklearn.linear_model import LinearRegression

# app = Flask(__name__)
# CORS(app)

# # ---------------------------- STOCK SYMBOL VALIDATION ----------------------------
# @app.route('/validate_stock', methods=['GET'])
# def validate_stock():
#     symbol = request.args.get('symbol')
#     if not symbol:
#         return jsonify({"valid": False, "error": "Stock symbol is required"}), 400
    
#     try:
#         stock = yf.Ticker(symbol)
#         if stock.info.get("regularMarketPrice") is None:
#             return jsonify({"valid": False})
#         return jsonify({"valid": True})
#     except Exception as e:
#         return jsonify({"valid": False, "error": str(e)})

# # ---------------------------- FETCH STOCK PRICE ----------------------------
# def get_stock_price(symbol):
#     try:
#         stock = yf.Ticker(symbol)
#         history = stock.history(period="1d")
#         if history.empty:
#             return None
#         return round(float(history["Close"].iloc[-1]), 2)
#     except Exception:
#         return None

# # ---------------------------- STOCK PRICE PREDICTION USING LINEAR REGRESSION ----------------------------
# def predict_stock_price(symbol):
#     stock = yf.Ticker(symbol)
#     history = stock.history(period="6mo")  # Get last 6 months of data
    
#     if history.empty or len(history) < 30:  # Ensure enough data points
#         return None
    
#     history['Days'] = np.arange(len(history)).reshape(-1, 1)  # Convert to numerical index
#     X = history['Days'].values.reshape(-1, 1)
#     y = history['Close'].values
    
#     model = LinearRegression()
#     model.fit(X, y)
    
#     future_day = np.array([[len(history) + 1]])  # Predict the next day's price
#     predicted_price = model.predict(future_day)[0]
    
#     return round(predicted_price, 2)

# # ---------------------------- RETIREMENT SAVINGS PROJECTION ----------------------------
# def calculate_retirement_savings(current_savings, annual_income, saving_rate, age, retirement_age):
#     years_to_retirement = retirement_age - age
#     annual_savings = (saving_rate / 100) * annual_income
#     interest_rate = 0.06  # Assuming a 6% annual return

#     projected_savings = current_savings
#     for _ in range(years_to_retirement):
#         projected_savings = (projected_savings + annual_savings) * (1 + interest_rate)

#     estimated_monthly_income = projected_savings * 0.04 / 12  # Assuming 4% withdrawal rule
#     return round(projected_savings, 2), round(estimated_monthly_income, 2)

# # ---------------------------- INVESTMENT STRATEGY ----------------------------
# def get_investment_strategy(risk_tolerance):
#     strategies = {
#         "High": "Invest more in stocks (80% stocks, 20% bonds).",
#         "Medium": "Balanced portfolio (60% stocks, 40% bonds).",
#         "Low": "Conservative approach (30% stocks, 70% bonds)."
#     }
#     return strategies.get(risk_tolerance, "Unknown risk level")

# # ---------------------------- MAIN API ENDPOINT (GET METHOD) ----------------------------
# @app.route('/predict', methods=['GET'])
# def predict():
#     try:
#         market_region = request.args.get("marketRegion")
#         symbol = request.args.get("stockSymbol")
#         age = request.args.get("age", type=int)
#         current_savings = request.args.get("savings", type=float)
#         annual_income = request.args.get("income", type=float)
#         saving_rate = request.args.get("savingRate", type=float)
#         retirement_age = request.args.get("retirementAge", type=int)
#         risk_tolerance = request.args.get("riskTolerance")

#         required_fields = [market_region, symbol, age, current_savings, annual_income, saving_rate, retirement_age, risk_tolerance]
#         if any(field is None or field == "" for field in required_fields):
#             return jsonify({"error": "Missing required input fields"}), 400

#         if age < 10 or age > 100 or retirement_age < 10 or retirement_age > 100:
#             return jsonify({"error": "Age must be between 10 and 100"}), 400

#         if saving_rate < 0 or saving_rate > 100:
#             return jsonify({"error": "Saving rate must be between 0 and 100"}), 400

#         currency = "₹" if market_region.upper() == "INDIA" else "$"

#         current_price = get_stock_price(symbol)
#         if current_price is None:
#             return jsonify({"error": "Stock data unavailable"}), 400

#         predicted_price = predict_stock_price(symbol)
#         if predicted_price is None:
#             return jsonify({"error": "Prediction unavailable due to insufficient data"}), 400

#         projected_savings, estimated_income = calculate_retirement_savings(
#             current_savings, annual_income, saving_rate, age, retirement_age
#         )

#         investment_strategy = get_investment_strategy(risk_tolerance)

#         response = {
#             "savings": f"{currency}{projected_savings}",
#             "monthlyIncome": f"{currency}{estimated_income}",
#             "currentPrice": f"{currency}{current_price}",
#             "predictedPrice": f"{currency}{predicted_price}",
#             "portfolio": investment_strategy,
#             "suggestedStocks": ["AAPL", "TSLA", "AMZN"] if risk_tolerance == "High" else ["GOOGL", "MSFT", "BRK.B"]
#         }

#         return jsonify(response)

#     except Exception as e:
#         return jsonify({"error": f"Server error: {str(e)}"}), 500

# # ---------------------------- RUN APP ----------------------------
# if __name__ == '__main__':
#     app.run(debug=True)














#3. Third code with numpy from flask_cors import CORS, yfinance, numpy, pandas, tensorflow, keras, Sequential, Dense, LSTM, MinMaxScaler--------------->

# from flask import Flask, request, jsonify
# from flask_cors import CORS
# import yfinance as yf
# import numpy as np
# import pandas as pd
# import tensorflow as tf
# from tensorflow import keras
# from tensorflow.keras.models import Sequential
# from tensorflow.keras.layers import Dense, LSTM
# from sklearn.preprocessing import MinMaxScaler

# app = Flask(__name__)
# CORS(app)

# # ---------------------------- STOCK SYMBOL VALIDATION ----------------------------
# @app.route('/validate_stock', methods=['GET'])
# def validate_stock():
#     symbol = request.args.get('symbol')
#     if not symbol:
#         return jsonify({"valid": False, "error": "Stock symbol is required"}), 400
    
#     try:
#         stock = yf.Ticker(symbol)
#         if stock.info.get("regularMarketPrice") is None:
#             return jsonify({"valid": False})
#         return jsonify({"valid": True})
#     except Exception as e:
#         return jsonify({"valid": False, "error": str(e)})

# # ---------------------------- FETCH STOCK PRICE ----------------------------
# def get_stock_price(symbol):
#     try:
#         stock = yf.Ticker(symbol)
#         history = stock.history(period="1d")
#         if history.empty:
#             return None
#         return round(float(history["Close"].iloc[-1]), 2)
#     except Exception:
#         return None

# # ---------------------------- STOCK PRICE PREDICTION USING LSTM (Deep Learning) ----------------------------
# def predict_stock_price(symbol):
#     stock = yf.Ticker(symbol)
#     history = stock.history(period="1y")  # Get last 1 year of data
    
#     if history.empty or len(history) < 60:  # Ensure enough data points
#         return None
    
#     data = history[['Close']].values
#     scaler = MinMaxScaler(feature_range=(0, 1))
#     scaled_data = scaler.fit_transform(data)
    
#     X_train = []
#     y_train = []
#     for i in range(50, len(scaled_data) - 1):
#         X_train.append(scaled_data[i-50:i, 0])
#         y_train.append(scaled_data[i, 0])
    
#     X_train, y_train = np.array(X_train), np.array(y_train)
#     X_train = np.reshape(X_train, (X_train.shape[0], X_train.shape[1], 1))
    
#     model = Sequential([
#         LSTM(units=50, return_sequences=True, input_shape=(X_train.shape[1], 1)),
#         LSTM(units=50, return_sequences=False),
#         Dense(units=25),
#         Dense(units=1)
#     ])
    
#     model.compile(optimizer='adam', loss='mean_squared_error')
#     model.fit(X_train, y_train, epochs=20, batch_size=16, verbose=0)
    
#     future_input = scaled_data[-50:].reshape(1, 50, 1)
#     predicted_price = model.predict(future_input)
#     predicted_price = scaler.inverse_transform(predicted_price.reshape(-1, 1))[0, 0]
    
#     return round(predicted_price, 2)

# # ---------------------------- RETIREMENT SAVINGS PROJECTION ----------------------------
# def calculate_retirement_savings(current_savings, annual_income, saving_rate, age, retirement_age):
#     years_to_retirement = retirement_age - age
#     annual_savings = (saving_rate / 100) * annual_income
#     interest_rate = 0.06  # Assuming a 6% annual return

#     projected_savings = current_savings
#     for _ in range(years_to_retirement):
#         projected_savings = (projected_savings + annual_savings) * (1 + interest_rate)

#     estimated_monthly_income = projected_savings * 0.04 / 12  # Assuming 4% withdrawal rule
#     return round(projected_savings, 2), round(estimated_monthly_income, 2)

# # ---------------------------- INVESTMENT STRATEGY ----------------------------
# def get_investment_strategy(risk_tolerance):
#     strategies = {
#         "High": "Invest more in stocks (80% stocks, 20% bonds).",
#         "Medium": "Balanced portfolio (60% stocks, 40% bonds).",
#         "Low": "Conservative approach (30% stocks, 70% bonds)."
#     }
#     return strategies.get(risk_tolerance, "Unknown risk level")

# # ---------------------------- MAIN API ENDPOINT (GET METHOD) ----------------------------
# @app.route('/predict', methods=['GET'])
# def predict():
#     try:
#         market_region = request.args.get("marketRegion")
#         symbol = request.args.get("stockSymbol")
#         age = request.args.get("age", type=int)
#         current_savings = request.args.get("savings", type=float)
#         annual_income = request.args.get("income", type=float)
#         saving_rate = request.args.get("savingRate", type=float)
#         retirement_age = request.args.get("retirementAge", type=int)
#         risk_tolerance = request.args.get("riskTolerance")

#         required_fields = [market_region, symbol, age, current_savings, annual_income, saving_rate, retirement_age, risk_tolerance]
#         if any(field is None or field == "" for field in required_fields):
#             return jsonify({"error": "Missing required input fields"}), 400

#         if age < 10 or age > 100 or retirement_age < 10 or retirement_age > 100:
#             return jsonify({"error": "Age must be between 10 and 100"}), 400

#         if saving_rate < 0 or saving_rate > 100:
#             return jsonify({"error": "Saving rate must be between 0 and 100"}), 400

#         currency = "₹" if market_region.upper() == "INDIA" else "$"

#         current_price = get_stock_price(symbol)
#         if current_price is None:
#             return jsonify({"error": "Stock data unavailable"}), 400

#         predicted_price = predict_stock_price(symbol)
#         if predicted_price is None:
#             return jsonify({"error": "Prediction unavailable due to insufficient data"}), 400

#         projected_savings, estimated_income = calculate_retirement_savings(
#             current_savings, annual_income, saving_rate, age, retirement_age
#         )

#         investment_strategy = get_investment_strategy(risk_tolerance)

#         response = {
#             "savings": f"{currency}{projected_savings}",
#             "monthlyIncome": f"{currency}{estimated_income}",
#             "currentPrice": f"{currency}{current_price}",
#             "predictedPrice": f"{currency}{predicted_price}",
#             "portfolio": investment_strategy,
#             "suggestedStocks": ["AAPL", "TSLA", "AMZN"] if risk_tolerance == "High" else ["GOOGL", "MSFT", "BRK.B"]
#         }

#         return jsonify(response)

#     except Exception as e:
#         return jsonify({"error": f"Server error: {str(e)}"}), 500

# # ---------------------------- RUN APP ----------------------------
# if __name__ == '__main__':
#     app.run(debug=True)
