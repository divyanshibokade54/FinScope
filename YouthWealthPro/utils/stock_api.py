import os
import requests
import logging
import pandas as pd
from datetime import datetime, timedelta

# Configure API keys
ALPHA_VANTAGE_API_KEY = os.environ.get("ALPHA_VANTAGE_API_KEY", "demo")
YAHOO_FINANCE_API_KEY = os.environ.get("YAHOO_FINANCE_API_KEY", "")

logger = logging.getLogger(__name__)

def get_stock_data(symbol, timeframe='daily', outputsize='compact'):
    """
    Fetches stock data from Alpha Vantage API
    
    Args:
        symbol (str): Stock symbol
        timeframe (str): Time series interval (daily, weekly, monthly)
        outputsize (str): Amount of data to return (compact or full)
        
    Returns:
        dict: Stock data including time series, metadata, and indicators
    """
    try:
        function = f"TIME_SERIES_{timeframe.upper()}"
        url = f"https://www.alphavantage.co/query?function={function}&symbol={symbol}&outputsize={outputsize}&apikey={ALPHA_VANTAGE_API_KEY}"
        
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        # Check if we have valid data
        if "Error Message" in data:
            logger.error(f"Alpha Vantage API error: {data['Error Message']}")
            raise Exception(data["Error Message"])
            
        # Format the data for easier consumption
        time_series_key = next((k for k in data.keys() if 'Time Series' in k), None)
        
        if not time_series_key:
            logger.error(f"Unexpected Alpha Vantage API response format: {data.keys()}")
            raise Exception("Unexpected API response format")
            
        time_series = data[time_series_key]
        
        # Convert to format suitable for charts
        dates = []
        prices = []
        volumes = []
        
        for date, values in time_series.items():
            dates.append(date)
            prices.append(float(values.get('4. close', 0)))
            volumes.append(int(values.get('5. volume', 0)))
            
        # Calculate simple moving averages
        if len(prices) >= 20:
            sma_20 = calculate_sma(prices, 20)
        else:
            sma_20 = []
            
        if len(prices) >= 50:
            sma_50 = calculate_sma(prices, 50)
        else:
            sma_50 = []
            
        # Reverse lists so they're in chronological order
        dates.reverse()
        prices.reverse()
        volumes.reverse()
        
        return {
            "symbol": symbol,
            "dates": dates,
            "prices": prices,
            "volumes": volumes,
            "sma_20": sma_20,
            "sma_50": sma_50,
            "metadata": data.get("Meta Data", {})
        }
    
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching stock data: {str(e)}")
        raise Exception(f"Failed to fetch stock data: {str(e)}")
    except Exception as e:
        logger.error(f"Error processing stock data: {str(e)}")
        raise Exception(f"Failed to process stock data: {str(e)}")

def calculate_sma(prices, window):
    """Calculate simple moving average"""
    if len(prices) < window:
        return []
        
    sma = []
    for i in range(len(prices) - window + 1):
        sma.append(sum(prices[i:i+window]) / window)
    
    # Pad with None values to align with price data
    padding = [None] * (window - 1)
    return padding + sma

def get_top_stocks_by_sector(sector, limit=5):
    """
    Fetches top performing stocks in a specific sector
    
    Args:
        sector (str): Sector name
        limit (int): Number of stocks to return
        
    Returns:
        list: Top stocks in the sector
    """
    sectors = {
        "tech": ["AAPL", "MSFT", "GOOGL", "AMZN", "META"],
        "pharma": ["JNJ", "PFE", "MRK", "ABBV", "AMGN"],
        "energy": ["XOM", "CVX", "BP", "SHEL", "COP"],
        "finance": ["JPM", "BAC", "WFC", "C", "GS"],
        "consumer": ["PG", "KO", "PEP", "WMT", "COST"],
        "industrial": ["GE", "BA", "CAT", "MMM", "HON"],
        "telecom": ["VZ", "T", "TMUS", "CMCSA", "CHTR"],
        "utilities": ["NEE", "DUK", "SO", "D", "AEP"]
    }
    
    sector = sector.lower()
    if sector not in sectors:
        return []
        
    result = []
    for symbol in sectors[sector][:limit]:
        try:
            # Get basic info for each stock
            stock_data = get_stock_data(symbol, outputsize='compact')
            
            # Calculate simple performance metrics
            first_price = stock_data["prices"][0] if stock_data["prices"] else 0
            last_price = stock_data["prices"][-1] if stock_data["prices"] else 0
            
            if first_price > 0:
                performance = ((last_price - first_price) / first_price) * 100
            else:
                performance = 0
                
            result.append({
                "symbol": symbol,
                "name": get_company_name(symbol),
                "current_price": last_price,
                "performance": round(performance, 2)
            })
        except Exception as e:
            logger.error(f"Error fetching data for {symbol}: {str(e)}")
            
    # Sort by performance
    result.sort(key=lambda x: x["performance"], reverse=True)
    return result

def get_company_name(symbol):
    """Get company name for a given symbol (simplified implementation)"""
    company_names = {
        "AAPL": "Apple Inc.",
        "MSFT": "Microsoft Corporation",
        "GOOGL": "Alphabet Inc.",
        "AMZN": "Amazon.com Inc.",
        "META": "Meta Platforms Inc.",
        "JNJ": "Johnson & Johnson",
        "PFE": "Pfizer Inc.",
        "MRK": "Merck & Co.",
        "ABBV": "AbbVie Inc.",
        "AMGN": "Amgen Inc.",
        "XOM": "Exxon Mobil Corporation",
        "CVX": "Chevron Corporation",
        "BP": "BP p.l.c.",
        "SHEL": "Shell plc",
        "COP": "ConocoPhillips",
        "JPM": "JPMorgan Chase & Co.",
        "BAC": "Bank of America Corporation",
        "WFC": "Wells Fargo & Company",
        "C": "Citigroup Inc.",
        "GS": "The Goldman Sachs Group Inc.",
        "PG": "The Procter & Gamble Company",
        "KO": "The Coca-Cola Company",
        "PEP": "PepsiCo Inc.",
        "WMT": "Walmart Inc.",
        "COST": "Costco Wholesale Corporation",
        "GE": "General Electric Company",
        "BA": "The Boeing Company",
        "CAT": "Caterpillar Inc.",
        "MMM": "3M Company",
        "HON": "Honeywell International Inc.",
        "VZ": "Verizon Communications Inc.",
        "T": "AT&T Inc.",
        "TMUS": "T-Mobile US Inc.",
        "CMCSA": "Comcast Corporation",
        "CHTR": "Charter Communications Inc.",
        "NEE": "NextEra Energy Inc.",
        "DUK": "Duke Energy Corporation",
        "SO": "The Southern Company",
        "D": "Dominion Energy Inc.",
        "AEP": "American Electric Power Company Inc."
    }
    
    return company_names.get(symbol, f"Unknown ({symbol})")
