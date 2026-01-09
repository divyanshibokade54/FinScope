import logging
import random
from utils import stock_api

logger = logging.getLogger(__name__)

def get_stock_recommendations(financial_profile, preferences, market_awareness):
    """
    Generates stock recommendations based on user preferences
    
    Args:
        financial_profile (dict): User's financial profile
        preferences (dict): User's sector preferences
        market_awareness (dict): User's market awareness settings
        
    Returns:
        dict: Stock recommendations and related information
    """
    try:
        budget = financial_profile.get('budget', '₹10k')
        risk_appetite = financial_profile.get('risk_appetite', 'Medium')
        time_horizon = financial_profile.get('time_horizon', 'Medium')
        stock_types = financial_profile.get('stock_type', ['Large Cap'])
        
        sector_focus = preferences.get('sector_focus', ['Tech'])
        
        # Map risk appetite to stock types
        risk_mapping = {
            'Low': ['Large Cap', 'Blue Chip'],
            'Medium': ['Large Cap', 'Mid Cap'],
            'High': ['Mid Cap', 'Small Cap', 'Penny Stocks']
        }
        
        # Map time horizon to investment strategy
        horizon_mapping = {
            'Short': 'Short-term trading (3-12 months)',
            'Medium': 'Medium-term investment (1-3 years)',
            'Long': 'Long-term investment (3+ years)'
        }
        
        recommended_stocks = []
        investment_strategy = horizon_mapping.get(time_horizon, 'Medium-term investment (1-3 years)')
        
        # Get stock recommendations for each selected sector
        for sector in sector_focus:
            sector_stocks = stock_api.get_top_stocks_by_sector(sector, limit=3)
            recommended_stocks.extend(sector_stocks)
        
        # If no sectors were selected or no stocks were found, provide general recommendations
        if not recommended_stocks:
            recommended_stocks = stock_api.get_top_stocks_by_sector('tech', limit=2)
            recommended_stocks.extend(stock_api.get_top_stocks_by_sector('finance', limit=2))
            recommended_stocks.extend(stock_api.get_top_stocks_by_sector('consumer', limit=1))
        
        # Sort by performance
        recommended_stocks.sort(key=lambda x: x.get('performance', 0), reverse=True)
        
        # Determine budget allocation
        allocation = determine_budget_allocation(budget, risk_appetite, recommended_stocks)
        
        return {
            'stocks': recommended_stocks,
            'investment_strategy': investment_strategy,
            'budget_allocation': allocation,
            'risk_level': risk_appetite
        }
    
    except Exception as e:
        logger.error(f"Error generating stock recommendations: {str(e)}")
        # Return fallback recommendations
        return {
            'stocks': [
                {
                    'symbol': 'AAPL',
                    'name': 'Apple Inc.',
                    'current_price': 150.00,
                    'performance': 12.5
                },
                {
                    'symbol': 'MSFT',
                    'name': 'Microsoft Corporation',
                    'current_price': 280.00,
                    'performance': 15.2
                },
                {
                    'symbol': 'GOOGL',
                    'name': 'Alphabet Inc.',
                    'current_price': 1200.00,
                    'performance': 8.7
                }
            ],
            'investment_strategy': 'Medium-term investment (1-3 years)',
            'budget_allocation': {
                'AAPL': '40%',
                'MSFT': '35%',
                'GOOGL': '25%'
            },
            'risk_level': 'Medium'
        }

def determine_budget_allocation(budget, risk_appetite, recommended_stocks):
    """
    Determines budget allocation across recommended stocks
    
    Args:
        budget (str): User's budget
        risk_appetite (str): User's risk appetite
        recommended_stocks (list): List of recommended stocks
        
    Returns:
        dict: Percentage allocation for each stock
    """
    if not recommended_stocks:
        return {}
    
    # Determine allocation based on risk appetite
    if risk_appetite == 'Low':
        # Conservative allocation - more weight to safer stocks
        weights = [50, 30, 20, 10, 5]
    elif risk_appetite == 'High':
        # Aggressive allocation - more diversified
        weights = [30, 25, 20, 15, 10]
    else:
        # Moderate allocation
        weights = [40, 30, 20, 10, 5]
    
    # Ensure we have enough weights
    while len(weights) < len(recommended_stocks):
        weights.append(5)
    
    # Trim weights to match number of stocks
    weights = weights[:len(recommended_stocks)]
    
    # Normalize weights to sum to 100%
    total_weight = sum(weights)
    normalized_weights = [round((w / total_weight) * 100) for w in weights]
    
    # Adjust to ensure total is 100%
    adjustment = 100 - sum(normalized_weights)
    normalized_weights[0] += adjustment
    
    # Create allocation dictionary
    allocation = {}
    for i, stock in enumerate(recommended_stocks):
        allocation[stock['symbol']] = f"{normalized_weights[i]}%"
    
    return allocation

def generate_portfolio_strategy(financial_profile, preferences):
    """
    Generates portfolio strategy based on user preferences
    
    Args:
        financial_profile (dict): User's financial profile
        preferences (dict): User's sector preferences
        
    Returns:
        dict: Portfolio strategy recommendations
    """
    budget = financial_profile.get('budget', '₹10k')
    risk_appetite = financial_profile.get('risk_appetite', 'Medium')
    time_horizon = financial_profile.get('time_horizon', 'Medium')
    
    # Map budget to investment amount
    budget_mapping = {
        '₹10k': 10000,
        '₹50k': 50000,
        '₹1L+': 100000
    }
    investment_amount = budget_mapping.get(budget, 10000)
    
    # Map risk appetite to asset allocation
    allocation_mapping = {
        'Low': {
            'Stocks': 40,
            'Bonds': 40,
            'Fixed Deposits': 15,
            'Gold': 5
        },
        'Medium': {
            'Stocks': 60,
            'Bonds': 25,
            'Fixed Deposits': 10,
            'Gold': 5
        },
        'High': {
            'Stocks': 80,
            'Bonds': 10,
            'Fixed Deposits': 5,
            'Gold': 5
        }
    }
    
    asset_allocation = allocation_mapping.get(risk_appetite, allocation_mapping['Medium'])
    
    # Generate investment timeline based on time horizon
    timeline_mapping = {
        'Short': {
            'review_frequency': 'Monthly',
            'rebalancing': 'Quarterly',
            'expected_returns': '8-12% annualized'
        },
        'Medium': {
            'review_frequency': 'Quarterly',
            'rebalancing': 'Semi-annually',
            'expected_returns': '12-15% annualized'
        },
        'Long': {
            'review_frequency': 'Semi-annually',
            'rebalancing': 'Annually',
            'expected_returns': '15-18% annualized'
        }
    }
    
    investment_timeline = timeline_mapping.get(time_horizon, timeline_mapping['Medium'])
    
    # Strategy tips based on risk appetite and time horizon
    strategy_tips = [
        f"For a {risk_appetite.lower()} risk investor with a {time_horizon.lower()}-term horizon, focus on {get_focus_tip(risk_appetite, time_horizon)}.",
        f"Consider investing ₹{round(investment_amount * asset_allocation['Stocks'] / 100)} in stocks, prioritizing sectors matching your preferences.",
        f"Allocate approximately ₹{round(investment_amount * asset_allocation['Bonds'] / 100)} to bonds for stability.",
        f"Review your portfolio {investment_timeline['review_frequency'].lower()} and rebalance {investment_timeline['rebalancing'].lower()}.",
        f"With your profile, you can expect returns of around {investment_timeline['expected_returns']}."
    ]
    
    return {
        'asset_allocation': asset_allocation,
        'investment_amount': investment_amount,
        'timeline': investment_timeline,
        'strategy_tips': strategy_tips
    }

def get_focus_tip(risk_appetite, time_horizon):
    """Returns a specific investment focus tip based on risk and time horizon"""
    if risk_appetite == 'Low' and time_horizon == 'Short':
        return "high-quality blue-chip stocks and short-term government bonds"
    elif risk_appetite == 'Low' and time_horizon == 'Medium':
        return "dividend-yielding stocks and corporate bonds"
    elif risk_appetite == 'Low' and time_horizon == 'Long':
        return "index funds and government bonds"
    elif risk_appetite == 'Medium' and time_horizon == 'Short':
        return "a mix of large-cap and mid-cap stocks with some bond exposure"
    elif risk_appetite == 'Medium' and time_horizon == 'Medium':
        return "growth stocks in established sectors and quality corporate bonds"
    elif risk_appetite == 'Medium' and time_horizon == 'Long':
        return "a diversified portfolio of growth and value stocks with some international exposure"
    elif risk_appetite == 'High' and time_horizon == 'Short':
        return "momentum stocks and aggressive sector-focused ETFs"
    elif risk_appetite == 'High' and time_horizon == 'Medium':
        return "high-growth stocks in emerging sectors with some mid-cap exposure"
    elif risk_appetite == 'High' and time_horizon == 'Long':
        return "emerging market stocks, small-caps with high growth potential, and disruptive sector opportunities"
    else:
        return "a balanced portfolio of stocks and fixed-income investments"

def generate_risk_management_tips(financial_profile):
    """
    Generates risk management tips based on user profile
    
    Args:
        financial_profile (dict): User's financial profile
        
    Returns:
        dict: Risk management tips and guidelines
    """
    risk_appetite = financial_profile.get('risk_appetite', 'Medium')
    time_horizon = financial_profile.get('time_horizon', 'Medium')
    
    # Common risk management tips for all profiles
    common_tips = [
        "Never invest more than you can afford to lose.",
        "Diversify your investments across different sectors and asset classes.",
        "Keep an emergency fund equivalent to 3-6 months of expenses.",
        "Research thoroughly before making investment decisions."
    ]
    
    # Risk-specific tips
    risk_specific_tips = {
        'Low': [
            "Set stop-loss orders at 5-8% below purchase price.",
            "Allocate at least 50% of your portfolio to low-volatility assets.",
            "Focus on companies with strong fundamentals and dividend history.",
            "Consider capital preservation as a primary goal."
        ],
        'Medium': [
            "Set stop-loss orders at 10-15% below purchase price.",
            "Implement a core-satellite approach with 60-70% in core holdings.",
            "Have a mix of growth and value stocks for balanced exposure.",
            "Consider dollar-cost averaging for consistent investing."
        ],
        'High': [
            "Set stop-loss orders at 15-20% below purchase price.",
            "Don't allocate more than 5-10% of your portfolio to any single stock.",
            "Consider hedging strategies for high-risk positions.",
            "Be prepared for higher volatility and potential larger drawdowns."
        ]
    }
    
    # Time horizon specific tips
    time_specific_tips = {
        'Short': [
            "Be more conservative with position sizing.",
            "Have a clear exit strategy for each investment.",
            "Consider taking profits more frequently.",
            "Be cautious with leverage and margin trading."
        ],
        'Medium': [
            "Rebalance your portfolio quarterly or semi-annually.",
            "Consider a mix of tactical and strategic positions.",
            "Have both income and growth components in your portfolio.",
            "Monitor sector rotations for timely adjustments."
        ],
        'Long': [
            "Focus on companies with sustainable competitive advantages.",
            "Allow more time for positions to develop before making changes.",
            "Consider reinvesting dividends for compound growth.",
            "Take advantage of market corrections to add to quality positions."
        ]
    }
    
    # Select specific tips based on profile
    profile_tips = risk_specific_tips.get(risk_appetite, risk_specific_tips['Medium'])
    horizon_tips = time_specific_tips.get(time_horizon, time_specific_tips['Medium'])
    
    # Create warning signals based on risk appetite
    warning_signals = get_warning_signals(risk_appetite)
    
    return {
        'common_tips': common_tips,
        'profile_specific_tips': profile_tips,
        'time_horizon_tips': horizon_tips,
        'warning_signals': warning_signals
    }

def get_warning_signals(risk_appetite):
    """Returns warning signals based on risk appetite"""
    if risk_appetite == 'Low':
        return [
            "Stock price drops more than 5% in a week",
            "Company reduces or eliminates dividends",
            "Negative earnings surprise",
            "Major change in company management",
            "Increase in debt-to-equity ratio"
        ]
    elif risk_appetite == 'High':
        return [
            "Stock price drops more than 20% from recent high",
            "Trading volume spikes with price decline",
            "Technical indicators show reversal pattern",
            "Negative news on sector or regulatory changes",
            "Company misses growth targets consistently"
        ]
    else:  # Medium
        return [
            "Stock price drops more than 10% in a month",
            "Earnings growth slows for two consecutive quarters",
            "Industry peers showing weakness",
            "Insider selling increases significantly",
            "Technical indicators breach key support levels"
        ]
