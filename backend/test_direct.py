import requests
import json
from datetime import datetime, timedelta

def test_weather_api():
    print("Testing OpenWeatherMap API directly...")
    
    # Use the API key
    api_key = "671ef722f4b1aca31e3a5aa71077d1e4"
    lat = 40.7128
    lon = -74.0060
    
    # Test current weather
    print("\n=== Testing Current Weather ===")
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric"
    print(f"Request URL: {url}")
    
    try:
        response = requests.get(url, timeout=10)
        print(f"Status Code: {response.status_code}")
        print("Response:")
        print(json.dumps(response.json(), indent=2))
    except Exception as e:
        print(f"Error: {e}")
    
    # Test forecast
    print("\n=== Testing Forecast ===")
    url = f"https://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={api_key}&units=metric"
    print(f"Request URL: {url}")
    
    try:
        response = requests.get(url, timeout=10)
        print(f"Status Code: {response.status_code}")
        print("Response (first item):")
        data = response.json()
        if 'list' in data and len(data['list']) > 0:
            print(json.dumps(data['list'][0], indent=2))
        else:
            print("No forecast data found")
            print("Full response:", json.dumps(data, indent=2))
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_weather_api()
