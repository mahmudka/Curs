import requests
import time

class CurrencyAPI:
    """
    Handles interactions with the ExchangeRate-API (Open Access).
    Includes caching logic to minimize API calls.
    """
    
    # Open Access endpoint (no key required)
    BASE_URL = "https://open.er-api.com/v6/latest"
    
    def __init__(self):
        self._cache = {}  # { base_currency: (timestamp, rates_dict) }
        self._cache_duration = 3600  # Cache for 1 hour
        
    def fetch_rates(self, base_currency="USD"):
        """
        Fetches live rates for the given base currency.
        Uses memory cache if data is fresh.
        """
        current_time = time.time()
        
        # Check cache
        if base_currency in self._cache:
            timestamp, rates = self._cache[base_currency]
            if current_time - timestamp < self._cache_duration:
                return rates, "Cached"
        
        try:
            # Fetch from API
            url = f"{self.BASE_URL}/{base_currency}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("result") == "success":
                rates = data.get("rates", {})
                self._cache[base_currency] = (current_time, rates)
                return rates, "Live"
            else:
                raise Exception(f"API Error: {data.get('error-type', 'Unknown error')}")
                
        except requests.exceptions.RequestException as e:
            print(f"Connection Error: {e}")
            return None, str(e)

    def convert(self, amount, from_cur, to_cur, rates):
        """
        Performs the conversion calculation.
        """
        if not rates or from_cur not in rates or to_cur not in rates:
            return None
            
        # If the rates are relative to 'from_cur', it's direct.
        # Otherwise, cross-convert using the base from the rates dict.
        # In this API, rates are relative to the 'base' passed in fetch_rates.
        # To be safe, we calculate: (amount / rate_from) * rate_to
        rate_from = rates.get(from_cur, 1)
        rate_to = rates.get(to_cur, 1)
        
        return (amount / rate_from) * rate_to

    @staticmethod
    def format_currency(value):
        """Formats number with thousands separator and 2 decimal places."""
        try:
            return "{:,.2f}".format(float(value))
        except (ValueError, TypeError):
            return "0.00"
