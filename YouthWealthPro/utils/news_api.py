import os
import requests
import logging
from datetime import datetime, timedelta

# Configure API keys
NEWS_API_KEY = os.environ.get("NEWS_API_KEY", "")

logger = logging.getLogger(__name__)

def get_market_sentiment():
    """
    Fetches market news and analyzes sentiment
    
    Returns:
        dict: Market sentiment data with news articles and sentiment indicators
    """
    if not NEWS_API_KEY:
        logger.warning("No News API key provided, returning sample data")
        return get_sample_sentiment_data()
        
    try:
        # Calculate date range for news (last 3 days)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=3)
        
        # Format dates for the API
        from_date = start_date.strftime('%Y-%m-%d')
        to_date = end_date.strftime('%Y-%m-%d')
        
        url = f"https://newsapi.org/v2/everything?q=stock+market+finance&from={from_date}&to={to_date}&language=en&sortBy=popularity&apiKey={NEWS_API_KEY}"
        
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        if data.get('status') != 'ok':
            logger.error(f"News API error: {data.get('message', 'Unknown error')}")
            raise Exception(data.get('message', 'Unknown error'))
            
        articles = data.get('articles', [])
        
        # Process articles to determine sentiment
        positive_count = 0
        negative_count = 0
        neutral_count = 0
        
        for article in articles:
            # Simple sentiment analysis using keywords
            title = article.get('title', '').lower()
            description = article.get('description', '').lower()
            content = title + ' ' + description
            
            # Count positive and negative keywords
            positive_keywords = ['growth', 'rise', 'gain', 'positive', 'up', 'rally', 'surge', 'climbing', 'bullish']
            negative_keywords = ['decline', 'drop', 'fall', 'negative', 'down', 'plunge', 'tumble', 'bearish', 'crash']
            
            pos_matches = sum(1 for word in positive_keywords if word in content)
            neg_matches = sum(1 for word in negative_keywords if word in content)
            
            if pos_matches > neg_matches:
                article['sentiment'] = 'positive'
                positive_count += 1
            elif neg_matches > pos_matches:
                article['sentiment'] = 'negative'
                negative_count += 1
            else:
                article['sentiment'] = 'neutral'
                neutral_count += 1
        
        # Keep only the top 10 articles
        articles = articles[:10]
        
        # Calculate overall sentiment
        total = positive_count + negative_count + neutral_count
        if total > 0:
            positive_percentage = (positive_count / total) * 100
            negative_percentage = (negative_count / total) * 100
            neutral_percentage = (neutral_count / total) * 100
        else:
            positive_percentage = neutral_percentage = negative_percentage = 33.33
            
        # Determine overall sentiment label
        if positive_percentage > max(negative_percentage, neutral_percentage):
            sentiment_label = "Positive"
        elif negative_percentage > max(positive_percentage, neutral_percentage):
            sentiment_label = "Negative"
        else:
            sentiment_label = "Neutral"
            
        return {
            "articles": articles,
            "sentiment": {
                "label": sentiment_label,
                "positive": round(positive_percentage, 1),
                "negative": round(negative_percentage, 1),
                "neutral": round(neutral_percentage, 1)
            },
            "timestamp": datetime.now().isoformat()
        }
    
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching news data: {str(e)}")
        raise Exception(f"Failed to fetch news data: {str(e)}")
    except Exception as e:
        logger.error(f"Error processing news data: {str(e)}")
        raise Exception(f"Failed to process news data: {str(e)}")

def get_sample_sentiment_data():
    """Returns sample market sentiment data when API key is not available"""
    return {
        "articles": [
            {
                "source": {"id": "cnbc", "name": "CNBC"},
                "author": "Sarah Smith",
                "title": "Markets rally as economic data shows signs of recovery",
                "description": "Stock markets showed a strong rally following better-than-expected economic indicators.",
                "url": "https://www.cnbc.com/markets",
                "publishedAt": "2023-06-05T14:30:00Z",
                "sentiment": "positive"
            },
            {
                "source": {"id": "bloomberg", "name": "Bloomberg"},
                "author": "John Davis",
                "title": "Tech stocks lead market gains amid positive earnings",
                "description": "Technology sector shows strength as major companies report better-than-expected quarterly results.",
                "url": "https://www.bloomberg.com/markets",
                "publishedAt": "2023-06-05T13:45:00Z",
                "sentiment": "positive"
            },
            {
                "source": {"id": "reuters", "name": "Reuters"},
                "author": "Michael Johnson",
                "title": "Global markets steady as investors await central bank decisions",
                "description": "Traders maintain cautious stance ahead of key rate announcements from major central banks.",
                "url": "https://www.reuters.com/markets",
                "publishedAt": "2023-06-05T11:20:00Z",
                "sentiment": "neutral"
            },
            {
                "source": {"id": "ft", "name": "Financial Times"},
                "author": "Emily Brown",
                "title": "Oil prices drop on demand concerns and increased supply",
                "description": "Crude oil futures decline as economic growth forecasts are revised downward.",
                "url": "https://www.ft.com/markets",
                "publishedAt": "2023-06-05T10:15:00Z",
                "sentiment": "negative"
            },
            {
                "source": {"id": "wsj", "name": "Wall Street Journal"},
                "author": "David Wilson",
                "title": "Banking sector faces pressure amid concerns over loan defaults",
                "description": "Financial stocks underperform as analysts warn about increasing credit risks.",
                "url": "https://www.wsj.com/markets",
                "publishedAt": "2023-06-05T09:30:00Z",
                "sentiment": "negative"
            }
        ],
        "sentiment": {
            "label": "Neutral",
            "positive": 40.0,
            "negative": 40.0,
            "neutral": 20.0
        },
        "timestamp": datetime.now().isoformat()
    }

def get_economic_events():
    """
    Fetches upcoming economic events
    
    Returns:
        list: Upcoming economic events and announcements
    """
    # This would typically use a specialized API, but for simplicity
    # we'll return sample data
    
    current_date = datetime.now()
    
    events = [
        {
            "title": "Federal Reserve Interest Rate Decision",
            "date": (current_date + timedelta(days=5)).strftime("%Y-%m-%d"),
            "impact": "high",
            "description": "The Federal Reserve announces its decision on interest rates following the FOMC meeting."
        },
        {
            "title": "Quarterly GDP Report",
            "date": (current_date + timedelta(days=10)).strftime("%Y-%m-%d"),
            "impact": "high",
            "description": "Release of quarterly Gross Domestic Product growth figures."
        },
        {
            "title": "Consumer Price Index (CPI)",
            "date": (current_date + timedelta(days=7)).strftime("%Y-%m-%d"),
            "impact": "medium",
            "description": "Monthly release of consumer price inflation data."
        },
        {
            "title": "Unemployment Rate",
            "date": (current_date + timedelta(days=12)).strftime("%Y-%m-%d"),
            "impact": "medium",
            "description": "Monthly employment situation report including unemployment rate and job creation."
        },
        {
            "title": "Retail Sales Data",
            "date": (current_date + timedelta(days=8)).strftime("%Y-%m-%d"),
            "impact": "medium",
            "description": "Monthly report on consumer spending at retail establishments."
        }
    ]
    
    return events
