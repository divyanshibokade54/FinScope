import logging
from datetime import datetime

logger = logging.getLogger(__name__)

def generate_learning_path(learning_style):
    """
    Generates personalized learning path based on user preferences
    
    Args:
        learning_style (dict): User's learning style preferences
        
    Returns:
        dict: Learning content and path
    """
    knowledge_level = learning_style.get('knowledge_level', 'Beginner')
    preferred_modes = learning_style.get('mode', ['Articles'])
    topics = learning_style.get('topics', ['Technical Analysis'])
    
    try:
        # Build the learning path
        content_library = get_content_library()
        
        # Filter content by knowledge level
        filtered_content = [content for content in content_library 
                          if content['level'] == knowledge_level]
        
        # Further filter by preferred modes and topics
        if preferred_modes and topics:
            content_by_preference = [content for content in filtered_content
                                    if content['type'] in preferred_modes and
                                       content['topic'] in topics]
        elif preferred_modes:
            content_by_preference = [content for content in filtered_content
                                    if content['type'] in preferred_modes]
        elif topics:
            content_by_preference = [content for content in filtered_content
                                    if content['topic'] in topics]
        else:
            content_by_preference = filtered_content
            
        # If no content matches all criteria, fallback to knowledge level only
        if not content_by_preference:
            content_by_preference = filtered_content
            
        # If still no content, get all content and filter by knowledge level
        if not content_by_preference:
            content_by_preference = [content for content in content_library
                                    if content['level'] == knowledge_level]
            
        # Generate progression path
        next_level = get_next_level(knowledge_level)
        progression_path = {
            'current_level': knowledge_level,
            'next_level': next_level,
            'required_topics': get_required_topics(knowledge_level),
            'recommended_sequence': get_recommended_sequence(knowledge_level, topics)
        }
        
        # Find related topics based on user interests
        related_topics = get_related_topics(topics)
        
        return {
            'learning_content': content_by_preference,
            'progression_path': progression_path,
            'related_topics': related_topics,
            'timestamp': datetime.now().isoformat()
        }
    
    except Exception as e:
        logger.error(f"Error generating learning path: {str(e)}")
        # Return basic fallback content
        return {
            'learning_content': get_fallback_content(knowledge_level),
            'progression_path': {
                'current_level': knowledge_level,
                'next_level': get_next_level(knowledge_level),
                'required_topics': ['Investment Basics', 'Risk Management'],
                'recommended_sequence': ['Start with basics', 'Progress to intermediate concepts']
            },
            'related_topics': ['Investment Strategies', 'Portfolio Management'],
            'timestamp': datetime.now().isoformat()
        }

def get_content_library():
    """
    Returns a library of educational content
    
    Returns:
        list: Educational content items
    """
    return [
        # Beginner Level Content
        {
            'id': 'b1',
            'title': 'Introduction to Stock Markets',
            'description': 'Learn the basics of how stock markets work and why they exist.',
            'type': 'Articles',
            'topic': 'Investment Basics',
            'level': 'Beginner',
            'duration': '10 minutes'
        },
        {
            'id': 'b2',
            'title': 'Understanding Stock Types',
            'description': 'Learn about different types of stocks: blue-chip, growth, value, and income stocks.',
            'type': 'Articles',
            'topic': 'Investment Basics',
            'level': 'Beginner',
            'duration': '12 minutes'
        },
        {
            'id': 'b3',
            'title': 'Stock Market Terminology',
            'description': 'Master the essential vocabulary used in stock markets and investing.',
            'type': 'Articles',
            'topic': 'Investment Basics',
            'level': 'Beginner',
            'duration': '15 minutes'
        },
        {
            'id': 'b4',
            'title': 'Introduction to Technical Analysis',
            'description': 'Learn the basics of chart reading and price patterns.',
            'type': 'Videos',
            'topic': 'Technical Analysis',
            'level': 'Beginner',
            'duration': '20 minutes'
        },
        {
            'id': 'b5',
            'title': 'Basics of Fundamental Analysis',
            'description': 'Understand how to evaluate a company\'s financial health.',
            'type': 'Videos',
            'topic': 'Fundamental Analysis',
            'level': 'Beginner',
            'duration': '25 minutes'
        },
        {
            'id': 'b6',
            'title': 'Risk Management for Beginners',
            'description': 'Learn the importance of risk management and basic strategies.',
            'type': 'Articles',
            'topic': 'Risk Management',
            'level': 'Beginner',
            'duration': '10 minutes'
        },
        {
            'id': 'b7',
            'title': 'Stock Market Basics Quiz',
            'description': 'Test your knowledge of stock market fundamentals.',
            'type': 'Quizzes',
            'topic': 'Investment Basics',
            'level': 'Beginner',
            'duration': '15 minutes'
        },
        {
            'id': 'b8',
            'title': 'Understanding Market Psychology',
            'description': 'Learn how emotions affect investment decisions.',
            'type': 'Videos',
            'topic': 'Trading Psychology',
            'level': 'Beginner',
            'duration': '15 minutes'
        },
        
        # Intermediate Level Content
        {
            'id': 'i1',
            'title': 'Intermediate Technical Analysis',
            'description': 'Learn about more advanced chart patterns and indicators.',
            'type': 'Articles',
            'topic': 'Technical Analysis',
            'level': 'Intermediate',
            'duration': '20 minutes'
        },
        {
            'id': 'i2',
            'title': 'Moving Averages and Momentum Indicators',
            'description': 'Understand how to use moving averages and momentum indicators for better entries and exits.',
            'type': 'Videos',
            'topic': 'Technical Analysis',
            'level': 'Intermediate',
            'duration': '30 minutes'
        },
        {
            'id': 'i3',
            'title': 'Financial Statement Analysis',
            'description': 'Deep dive into balance sheets, income statements, and cash flow statements.',
            'type': 'Articles',
            'topic': 'Fundamental Analysis',
            'level': 'Intermediate',
            'duration': '25 minutes'
        },
        {
            'id': 'i4',
            'title': 'Valuation Metrics and Ratios',
            'description': 'Learn about P/E, P/B, EV/EBITDA, and other key ratios.',
            'type': 'Videos',
            'topic': 'Fundamental Analysis',
            'level': 'Intermediate',
            'duration': '35 minutes'
        },
        {
            'id': 'i5',
            'title': 'Portfolio Construction Strategies',
            'description': 'Understand asset allocation and portfolio diversification strategies.',
            'type': 'Articles',
            'topic': 'Portfolio Management',
            'level': 'Intermediate',
            'duration': '20 minutes'
        },
        {
            'id': 'i6',
            'title': 'Technical Analysis Quiz',
            'description': 'Test your knowledge of chart patterns and indicators.',
            'type': 'Quizzes',
            'topic': 'Technical Analysis',
            'level': 'Intermediate',
            'duration': '20 minutes'
        },
        {
            'id': 'i7',
            'title': 'Understanding Market Sectors',
            'description': 'Learn about different market sectors and their characteristics.',
            'type': 'Articles',
            'topic': 'Market Analysis',
            'level': 'Intermediate',
            'duration': '15 minutes'
        },
        {
            'id': 'i8',
            'title': 'Managing Trading Emotions',
            'description': 'Advanced strategies for controlling emotions during trading.',
            'type': 'Videos',
            'topic': 'Trading Psychology',
            'level': 'Intermediate',
            'duration': '25 minutes'
        },
        
        # Expert Level Content
        {
            'id': 'e1',
            'title': 'Advanced Chart Patterns and Market Structure',
            'description': 'Master complex chart patterns and understand market structure.',
            'type': 'Articles',
            'topic': 'Technical Analysis',
            'level': 'Expert',
            'duration': '30 minutes'
        },
        {
            'id': 'e2',
            'title': 'Intermarket Analysis',
            'description': 'Learn how different markets affect each other and how to use this information.',
            'type': 'Videos',
            'topic': 'Technical Analysis',
            'level': 'Expert',
            'duration': '40 minutes'
        },
        {
            'id': 'e3',
            'title': 'Advanced Fundamental Analysis',
            'description': 'Learn about discounted cash flow models and other advanced valuation techniques.',
            'type': 'Articles',
            'topic': 'Fundamental Analysis',
            'level': 'Expert',
            'duration': '35 minutes'
        },
        {
            'id': 'e4',
            'title': 'Sector and Industry Analysis',
            'description': 'Understand how to analyze sectors and industries for investment opportunities.',
            'type': 'Videos',
            'topic': 'Fundamental Analysis',
            'level': 'Expert',
            'duration': '35 minutes'
        },
        {
            'id': 'e5',
            'title': 'Advanced Options Strategies',
            'description': 'Learn complex options strategies for income and hedging.',
            'type': 'Articles',
            'topic': 'Derivatives',
            'level': 'Expert',
            'duration': '45 minutes'
        },
        {
            'id': 'e6',
            'title': 'Algorithmic Trading Concepts',
            'description': 'Introduction to the principles of algorithmic trading.',
            'type': 'Videos',
            'topic': 'Algorithmic Trading',
            'level': 'Expert',
            'duration': '40 minutes'
        },
        {
            'id': 'e7',
            'title': 'Advanced Risk Management Quiz',
            'description': 'Test your knowledge of sophisticated risk management techniques.',
            'type': 'Quizzes',
            'topic': 'Risk Management',
            'level': 'Expert',
            'duration': '25 minutes'
        },
        {
            'id': 'e8',
            'title': 'Developing a Trading Plan',
            'description': 'Learn to create a comprehensive trading plan for consistent results.',
            'type': 'Articles',
            'topic': 'Trading Psychology',
            'level': 'Expert',
            'duration': '30 minutes'
        }
    ]

def get_next_level(current_level):
    """Returns the next knowledge level after the current one"""
    levels = ['Beginner', 'Intermediate', 'Expert']
    try:
        current_index = levels.index(current_level)
        if current_index < len(levels) - 1:
            return levels[current_index + 1]
        else:
            return 'Advanced Mastery'
    except (ValueError, IndexError):
        return 'Intermediate'  # Default fallback

def get_required_topics(knowledge_level):
    """Returns required topics for a given knowledge level"""
    if knowledge_level == 'Beginner':
        return ['Investment Basics', 'Technical Analysis', 'Fundamental Analysis', 'Risk Management']
    elif knowledge_level == 'Intermediate':
        return ['Advanced Technical Analysis', 'Financial Statement Analysis', 'Portfolio Management']
    elif knowledge_level == 'Expert':
        return ['Advanced Market Analysis', 'Complex Trading Strategies', 'Institutional Trading Concepts']
    else:
        return ['Investment Basics', 'Technical Analysis']

def get_recommended_sequence(knowledge_level, topics=None):
    """Returns recommended learning sequence for a given knowledge level"""
    if not topics:
        topics = []
        
    if knowledge_level == 'Beginner':
        return [
            "Start with Investment Basics to understand market fundamentals",
            "Learn basic Technical Analysis to understand price movements",
            "Study Risk Management to protect your investments",
            "Explore basic Trading Psychology concepts to manage emotions"
        ]
    elif knowledge_level == 'Intermediate':
        return [
            "Deepen your understanding of Technical Analysis with advanced patterns",
            "Learn to analyze financial statements for fundamental analysis",
            "Study portfolio construction and asset allocation strategies",
            "Improve your trading psychology to handle more complex situations"
        ]
    elif knowledge_level == 'Expert':
        return [
            "Master advanced chart patterns and intermarket analysis",
            "Learn sophisticated valuation models for fundamental analysis",
            "Explore algorithmic trading concepts and systems development",
            "Develop advanced risk management techniques for complex portfolios"
        ]
    else:
        return [
            "Start with the basics of investing and market mechanics",
            "Progress to understanding price movements and patterns",
            "Learn how to evaluate stocks based on company fundamentals",
            "Develop your knowledge of risk management techniques"
        ]

def get_related_topics(topics):
    """Returns related topics based on user interests"""
    topic_relationships = {
        'Technical Analysis': ['Chart Patterns', 'Indicators', 'Price Action', 'Market Structure'],
        'Fundamental Analysis': ['Financial Statements', 'Valuation Models', 'Economic Indicators', 'Sector Analysis'],
        'Trading Psychology': ['Behavioral Finance', 'Risk Management', 'Trading Journal', 'Discipline'],
        'Investment Basics': ['Asset Classes', 'Market Mechanics', 'Order Types', 'Investment Vehicles'],
        'Risk Management': ['Position Sizing', 'Stop Loss Strategies', 'Portfolio Hedging', 'Risk/Reward Ratio'],
        'Portfolio Management': ['Asset Allocation', 'Diversification', 'Rebalancing', 'Performance Tracking']
    }
    
    related = []
    for topic in topics:
        if topic in topic_relationships:
            related.extend(topic_relationships[topic])
    
    # Remove duplicates and limit to 10 items
    related = list(dict.fromkeys(related))[:10]
    
    return related

def get_fallback_content(knowledge_level):
    """Returns fallback content for a given knowledge level"""
    if knowledge_level == 'Beginner':
        return [
            {
                'id': 'fb1',
                'title': 'Introduction to Stock Markets',
                'description': 'Learn the basics of how stock markets work and why they exist.',
                'type': 'Articles',
                'topic': 'Investment Basics',
                'level': 'Beginner',
                'duration': '10 minutes'
            },
            {
                'id': 'fb2',
                'title': 'Understanding Stock Types',
                'description': 'Learn about different types of stocks: blue-chip, growth, value, and income stocks.',
                'type': 'Articles',
                'topic': 'Investment Basics',
                'level': 'Beginner',
                'duration': '12 minutes'
            }
        ]
    elif knowledge_level == 'Intermediate':
        return [
            {
                'id': 'fb3',
                'title': 'Intermediate Technical Analysis',
                'description': 'Learn about more advanced chart patterns and indicators.',
                'type': 'Articles',
                'topic': 'Technical Analysis',
                'level': 'Intermediate',
                'duration': '20 minutes'
            },
            {
                'id': 'fb4',
                'title': 'Moving Averages and Momentum Indicators',
                'description': 'Understand how to use moving averages and momentum indicators for better entries and exits.',
                'type': 'Videos',
                'topic': 'Technical Analysis',
                'level': 'Intermediate',
                'duration': '30 minutes'
            }
        ]
    else:  # Expert
        return [
            {
                'id': 'fb5',
                'title': 'Advanced Chart Patterns and Market Structure',
                'description': 'Master complex chart patterns and understand market structure.',
                'type': 'Articles',
                'topic': 'Technical Analysis',
                'level': 'Expert',
                'duration': '30 minutes'
            },
            {
                'id': 'fb6',
                'title': 'Intermarket Analysis',
                'description': 'Learn how different markets affect each other and how to use this information.',
                'type': 'Videos',
                'topic': 'Technical Analysis',
                'level': 'Expert',
                'duration': '40 minutes'
            }
        ]
