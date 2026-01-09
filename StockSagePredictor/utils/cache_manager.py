import json
import os
import time
from datetime import datetime

# Cache directory
CACHE_DIR = "cache"

# Ensure cache directory exists
if not os.path.exists(CACHE_DIR):
    os.makedirs(CACHE_DIR)

def get_cache_filepath(key):
    """
    Generate a filesystem path for a cache key
    
    Args:
        key (str): Cache key
        
    Returns:
        str: Cache file path
    """
    # Convert key to a valid filename
    safe_key = "".join(c if c.isalnum() else "_" for c in key)
    return os.path.join(CACHE_DIR, f"{safe_key}.json")

def get_cached_data(key):
    """
    Get data from cache if exists and not expired
    
    Args:
        key (str): Cache key
        
    Returns:
        mixed: Cached data or None if not found or expired
    """
    cache_file = get_cache_filepath(key)
    
    # If cache file doesn't exist, return None
    if not os.path.exists(cache_file):
        return None
    
    try:
        with open(cache_file, 'r') as f:
            cache_data = json.load(f)
        
        # Check if cache has expired
        if 'expires_at' in cache_data and time.time() > cache_data['expires_at']:
            # Cache expired, remove it
            os.remove(cache_file)
            return None
        
        return cache_data['data']
    except Exception as e:
        # If any error occurs, return None
        print(f"Cache error for {key}: {str(e)}")
        return None

def cache_data(key, data, expire_seconds=3600):
    """
    Save data to cache
    
    Args:
        key (str): Cache key
        data (mixed): Data to cache
        expire_seconds (int): Cache expiration time in seconds
        
    Returns:
        bool: True if successful, False otherwise
    """
    cache_file = get_cache_filepath(key)
    
    try:
        cache_content = {
            'created_at': time.time(),
            'expires_at': time.time() + expire_seconds,
            'data': data
        }
        
        with open(cache_file, 'w') as f:
            json.dump(cache_content, f)
        
        return True
    except Exception as e:
        print(f"Error caching data for {key}: {str(e)}")
        return False

def clear_expired_cache():
    """Clear all expired cache files"""
    now = time.time()
    
    for filename in os.listdir(CACHE_DIR):
        if not filename.endswith('.json'):
            continue
        
        filepath = os.path.join(CACHE_DIR, filename)
        
        try:
            with open(filepath, 'r') as f:
                cache_data = json.load(f)
            
            if 'expires_at' in cache_data and now > cache_data['expires_at']:
                os.remove(filepath)
        except Exception:
            # If we can't read the cache file, remove it
            try:
                os.remove(filepath)
            except Exception:
                pass
