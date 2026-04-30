import sys
import os
import io
import contextlib
from datetime import datetime, timedelta

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def capture_output(func, *args, **kwargs):
    """Capture print output from a function"""
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        result = func(*args, **kwargs)
    return f.getvalue(), result

def test_weather():
    print("Testing weather function...")
    from app import get_weather_forecast
    
    # Test with New York coordinates and tomorrow's date
    lat = 40.7128
    lon = -74.0060
    tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
    
    print(f"Testing with lat={lat}, lon={lon}, date={tomorrow}")
    
    # Capture all output from the function
    output, result = capture_output(get_weather_forecast, lat, lon, tomorrow)
    
    print("\n=== Function Output ===")
    print(output.strip())
    print("\n=== Function Return Value ===")
    print(result)

if __name__ == "__main__":
    test_weather()
