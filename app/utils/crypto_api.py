import requests
from app import cache

BASE_URL = "https://api.coingecko.com/api/v3"

def fetch_top_coins(per_page=50):
    """Fetch top coins sorted by market cap."""
    cache_key = f"top_coins_{per_page}"
    cached_data = cache.get(cache_key)
    if cached_data:
        return cached_data
        
    try:
        response = requests.get(f"{BASE_URL}/coins/markets", params={
            'vs_currency': 'usd',
            'order': 'market_cap_desc',
            'per_page': per_page,
            'page': 1,
            'sparkline': False
        })
        response.raise_for_status()
        data = response.json()
        cache.set(cache_key, data, timeout=300) # Cache for 5 mins
        return data
    except Exception as e:
        print(f"Error fetching top coins: {e}")
        return []

def fetch_coin_details(coin_ids):
    """Fetch current details for specific coin IDs."""
    if not coin_ids:
        return []
        
    try:
        response = requests.get(f"{BASE_URL}/coins/markets", params={
            'vs_currency': 'usd',
            'ids': ','.join(coin_ids),
            'sparkline': False
        })
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error fetching coin details: {e}")
        return []
