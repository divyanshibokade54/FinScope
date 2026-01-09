import yfinance as yf
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_absolute_error
from datetime import datetime, timedelta
import logging
from utils.cache_manager import get_cached_data, cache_data

# Configure logging
logger = logging.getLogger(__name__)

def format_indian_symbol(symbol):
    """
    Format symbol for Indian stocks by adding .NS suffix if not present
    """
    if not symbol.endswith(('.NS', '.BO')):
        return f"{symbol}.NS"
    return symbol

def validate_stock_symbol(symbol):
    """
    Validate if a stock symbol exists and has data
    
    Args:
        symbol (str): Stock symbol to validate
        
    Returns:
        dict: Response with validation result
    """
    # Format symbol for Indian market
    symbol = format_indian_symbol(symbol)
    
    # Check cache first (with very short cache time for real-time data)
    cache_key = f"validation_{symbol}"
    cached_result = get_cached_data(cache_key)
    
    if cached_result:
        logger.debug(f"Using cached validation for {symbol}")
        return cached_result
    
    try:
        stock = yf.Ticker(symbol)
        info = stock.info
        
        # Check if we have basic price information
        if info.get("regularMarketPrice") is None:
            result = {"valid": False}
        else:
            # Get detailed info for Indian stocks
            result = {
                "valid": True,
                "name": info.get("longName", info.get("shortName", symbol)),
                "sector": info.get("sector", "N/A"),
                "industry": info.get("industry", "N/A"),
                "marketCap": info.get("marketCap", "N/A"),
                "currency": info.get("currency", "INR"),
                "exchange": info.get("exchange", "NSE"),
                "dayHigh": info.get("dayHigh", "N/A"),
                "dayLow": info.get("dayLow", "N/A"),
                "fiftyTwoWeekHigh": info.get("fiftyTwoWeekHigh", "N/A"),
                "fiftyTwoWeekLow": info.get("fiftyTwoWeekLow", "N/A"),
                "volume": info.get("volume", "N/A")
            }
        
        # Cache the result for a very short time to maintain real-time data
        cache_data(cache_key, result, expire_seconds=60)  # Cache for 1 minute
        
        return result
    except Exception as e:
        logger.error(f"Error validating stock {symbol}: {str(e)}")
        return {"valid": False, "error": str(e)}

def get_stock_price(symbol):
    """
    Get current stock price with real-time updates
    
    Args:
        symbol (str): Stock symbol
        
    Returns:
        float or None: Current stock price or None if not available
    """
    try:
        symbol = format_indian_symbol(symbol)
        
        # Check cache with very short expiration
        cache_key = f"price_{symbol}"
        cached_price = get_cached_data(cache_key)
        
        if cached_price:
            logger.debug(f"Using cached price for {symbol}")
            return cached_price
        
        stock = yf.Ticker(symbol)
        
        # Get real-time price data
        current_data = stock.history(period="1d", interval="1m")
        
        if current_data.empty:
            return None
            
        price = round(float(current_data["Close"].iloc[-1]), 2)
        
        # Cache for a very short time to maintain real-time data
        cache_data(cache_key, price, expire_seconds=30)  # Cache for 30 seconds
        
        return price
    except Exception as e:
        logger.error(f"Error getting stock price for {symbol}: {str(e)}")
        return None

def calculate_mape(y_true, y_pred):
    """
    Calculate Mean Absolute Percentage Error
    """
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    return np.mean(np.abs((y_true - y_pred) / y_true)) * 100

def evaluate_model(model, X_train, y_train, X_test, y_test):
    """
    Evaluate model performance using multiple metrics
    """
    # Training accuracy
    y_train_pred = model.predict(X_train)
    train_r2 = r2_score(y_train, y_train_pred)
    train_mape = calculate_mape(y_train, y_train_pred)
    
    # Testing accuracy
    y_test_pred = model.predict(X_test)
    test_r2 = r2_score(y_test, y_test_pred)
    test_mape = calculate_mape(y_test, y_test_pred)
    
    return {
        "train_r2": round(train_r2 * 100, 2),
        "train_mape": round(train_mape, 2),
        "test_r2": round(test_r2 * 100, 2),
        "test_mape": round(test_mape, 2)
    }

def predict_stock_price(symbol):
    """
    Main function to predict stock price with real-time data and accuracy metrics
    
    Args:
        symbol (str): Stock symbol
        
    Returns:
        dict: Prediction results with accuracy metrics
    """
    try:
        symbol = format_indian_symbol(symbol)
        
        # Get current price
        current_price = get_stock_price(symbol)
        if not current_price:
            return {"error": "Could not fetch current price"}
        
        # Get historical data for prediction
        stock = yf.Ticker(symbol)
        history = stock.history(period="60d", interval="1d")
        
        if history.empty:
            return {"error": "No historical data available"}
        
        # Prepare data for prediction
        dates = np.array(range(len(history))).reshape(-1, 1)
        prices = history['Close'].values
        
        # Split data into training and testing sets (80-20 split)
        train_size = int(0.8 * len(dates))
        X_train = dates[:train_size]
        y_train = prices[:train_size]
        X_test = dates[train_size:]
        y_test = prices[train_size:]
        
        # Create and train the model
        model = LinearRegression()
        model.fit(X_train, y_train)
        
        # Get model accuracy metrics
        accuracy_metrics = evaluate_model(model, X_train, y_train, X_test, y_test)
        
        # Predict next 7 days
        next_days = np.array(range(len(history), len(history) + 7)).reshape(-1, 1)
        predicted_prices = model.predict(next_days)
        
        # Calculate trend
        trend = "up" if predicted_prices[-1] > current_price else "down"
        
        # Get historical dates and prices for plotting
        historical_dates = history.index.strftime('%Y-%m-%d').tolist()
        historical_prices = history['Close'].round(2).tolist()
        
        # Calculate future dates for prediction
        future_dates = [(history.index[-1] + pd.Timedelta(days=x)).strftime('%Y-%m-%d') for x in range(1, 8)]
        
        # Calculate confidence score based on R² and MAPE
        confidence_score = round((accuracy_metrics["test_r2"] / 100) * (100 - accuracy_metrics["test_mape"]) / 100 * 100, 2)
        
        result = {
            "current_price": current_price,
            "predicted_price": round(float(predicted_prices[-1]), 2),
            "trend": trend,
            "historical_dates": historical_dates,
            "historical_prices": historical_prices,
            "prediction_dates": future_dates,
            "prediction_prices": predicted_prices.round(2).tolist(),
            "accuracy_metrics": accuracy_metrics,
            "confidence_score": confidence_score,
            "model_interpretation": {
                "r2_explanation": "R² score indicates how well the model fits the data (0-100%, higher is better)",
                "mape_explanation": "MAPE shows average percentage error in predictions (lower is better)",
                "confidence_explanation": f"Overall confidence score: {confidence_score}% (combines R² and MAPE)"
            }
        }
        
        return result
        
    except Exception as e:
        logger.error(f"Error predicting stock price for {symbol}: {str(e)}")
        return {"error": str(e)}
