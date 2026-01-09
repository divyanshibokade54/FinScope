import numpy as np
from datetime import datetime

def get_market_adjusted_returns(risk_tolerance):
    """
    Get market-adjusted return rates based on risk tolerance
    """
    base_returns = {
        "High": {
            "stocks": 0.12,  # 12% for stocks
            "bonds": 0.06,   # 6% for bonds
            "cash": 0.03,    # 3% for cash
            "real_estate": 0.08,  # 8% for real estate
            "gold": 0.05     # 5% for gold
        },
        "Medium": {
            "stocks": 0.09,  # 9% for stocks
            "bonds": 0.05,   # 5% for bonds
            "cash": 0.03,    # 3% for cash
            "real_estate": 0.06,  # 6% for real estate
            "gold": 0.04     # 4% for gold
        },
        "Low": {
            "stocks": 0.07,  # 7% for stocks
            "bonds": 0.04,   # 4% for bonds
            "cash": 0.03,    # 3% for cash
            "real_estate": 0.05,  # 5% for real estate
            "gold": 0.04     # 4% for gold
        }
    }
    return base_returns.get(risk_tolerance, base_returns["Medium"])

def get_portfolio_allocation(risk_tolerance, age):
    """
    Get dynamic portfolio allocation based on risk tolerance and age
    """
    # Base allocations
    allocations = {
        "High": {
            "stocks": 0.70,
            "bonds": 0.15,
            "cash": 0.05,
            "real_estate": 0.05,
            "gold": 0.05
        },
        "Medium": {
            "stocks": 0.50,
            "bonds": 0.30,
            "cash": 0.10,
            "real_estate": 0.05,
            "gold": 0.05
        },
        "Low": {
            "stocks": 0.30,
            "bonds": 0.45,
            "cash": 0.15,
            "real_estate": 0.05,
            "gold": 0.05
        }
    }
    
    # Age-based adjustment (reduce risk as age increases)
    base = allocations.get(risk_tolerance, allocations["Medium"])
    if age > 40:
        age_factor = min((age - 40) / 20, 1)  # Gradually adjust after age 40
        # Reduce stocks, increase bonds and cash
        stock_reduction = base["stocks"] * 0.3 * age_factor
        base["stocks"] -= stock_reduction
        base["bonds"] += stock_reduction * 0.7
        base["cash"] += stock_reduction * 0.3
    
    return base

def calculate_retirement_savings(current_savings, annual_income, saving_rate, age, retirement_age, risk_tolerance="Medium"):
    """
    Calculate projected retirement savings with dynamic portfolio allocation
    
    Args:
        current_savings (float): Current retirement savings
        annual_income (float): Annual income
        saving_rate (float): Percentage of income saved (0-100)
        age (int): Current age
        retirement_age (int): Age at retirement
        risk_tolerance (str): Risk tolerance level (High/Medium/Low)
        
    Returns:
        dict: Projected savings and monthly income with detailed breakdown
    """
    years_to_retirement = retirement_age - age
    
    if years_to_retirement <= 0:
        return {
            "projected_savings": current_savings,
            "monthly_income": current_savings * 0.04 / 12,
            "yearly_projections": [{"age": age, "savings": current_savings}]
        }
    
    annual_savings = (saving_rate / 100) * annual_income
    
    # Get market-adjusted returns and portfolio allocation
    returns = get_market_adjusted_returns(risk_tolerance)
    
    # Calculate projections year by year
    yearly_projections = []
    projected_savings = current_savings
    portfolio_values = {
        "stocks": 0,
        "bonds": 0,
        "cash": 0,
        "real_estate": 0,
        "gold": 0
    }
    
    for i in range(years_to_retirement + 1):
        current_age = age + i
        current_allocation = get_portfolio_allocation(risk_tolerance, current_age)
        
        # Calculate returns for each asset class
        new_portfolio = {}
        total_return = 0
        
        for asset, allocation in current_allocation.items():
            asset_value = projected_savings * allocation
            asset_return = returns[asset]
            new_portfolio[asset] = asset_value * (1 + asset_return)
            total_return += new_portfolio[asset]
        
        portfolio_values = new_portfolio.copy()
        
        yearly_projections.append({
            "age": current_age,
            "savings": round(projected_savings, 2),
            "portfolio": {k: round(v, 2) for k, v in portfolio_values.items()}
        })
        
        if i < years_to_retirement:
            projected_savings = (total_return + annual_savings)
    
    # Calculate safe withdrawal rate based on risk tolerance
    safe_withdrawal_rates = {
        "High": 0.045,   # 4.5% for high risk
        "Medium": 0.04,  # 4% for medium risk
        "Low": 0.035     # 3.5% for low risk
    }
    withdrawal_rate = safe_withdrawal_rates.get(risk_tolerance, 0.04)
    
    # Estimate monthly income using dynamic withdrawal rate
    estimated_monthly_income = projected_savings * withdrawal_rate / 12
    
    # Calculate expected returns for each asset class
    expected_returns = {
        asset: round(value * returns[asset], 2)
        for asset, value in portfolio_values.items()
    }
    
    return {
        "projected_savings": round(projected_savings, 2),
        "monthly_income": round(estimated_monthly_income, 2),
        "yearly_projections": yearly_projections,
        "final_portfolio": {k: round(v, 2) for k, v in portfolio_values.items()},
        "expected_annual_returns": expected_returns,
        "withdrawal_rate": withdrawal_rate * 100,  # Convert to percentage
        "portfolio_allocation": get_portfolio_allocation(risk_tolerance, retirement_age)
    }

def get_investment_strategy(risk_tolerance):
    """
    Get detailed investment strategy based on risk tolerance
    
    Args:
        risk_tolerance (str): Risk tolerance level
        
    Returns:
        dict: Detailed investment strategy
    """
    strategies = {
        "High": {
            "description": "Aggressive Growth Strategy",
            "allocation": "70% stocks, 15% bonds, 5% cash, 5% real estate, 5% gold",
            "stock_focus": "Growth stocks, emerging markets, small-cap companies",
            "bond_focus": "Corporate bonds, high-yield bonds",
            "investment_style": "Active management, tactical asset allocation",
            "rebalancing": "Quarterly portfolio rebalancing",
            "risk_management": "Diversification across sectors and regions",
            "expected_volatility": "High",
            "minimum_horizon": "10+ years",
            "suitable_for": "Young investors with long time horizons and high risk tolerance"
        },
        "Medium": {
            "description": "Balanced Growth Strategy",
            "allocation": "50% stocks, 30% bonds, 10% cash, 5% real estate, 5% gold",
            "stock_focus": "Blue-chip stocks, dividend-paying companies",
            "bond_focus": "Mix of government and corporate bonds",
            "investment_style": "Blend of active and passive management",
            "rebalancing": "Semi-annual portfolio rebalancing",
            "risk_management": "Regular portfolio diversification reviews",
            "expected_volatility": "Medium",
            "minimum_horizon": "5-10 years",
            "suitable_for": "Middle-aged investors seeking balance between growth and stability"
        },
        "Low": {
            "description": "Conservative Preservation Strategy",
            "allocation": "30% stocks, 45% bonds, 15% cash, 5% real estate, 5% gold",
            "stock_focus": "Large-cap, dividend-paying blue-chip companies",
            "bond_focus": "Government bonds, high-grade corporate bonds",
            "investment_style": "Passive management, buy and hold",
            "rebalancing": "Annual portfolio rebalancing",
            "risk_management": "Focus on capital preservation",
            "expected_volatility": "Low",
            "minimum_horizon": "2-5 years",
            "suitable_for": "Near-retirement investors prioritizing wealth preservation"
        }
    }
    
    return strategies.get(risk_tolerance, strategies["Medium"])
