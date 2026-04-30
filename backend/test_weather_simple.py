import sys
import os
import io
import contextlib

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def capture_output(func, *args, **kwargs):
    """Capture print output from a function"""
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        result = func(*args, **kwargs)
    return f.getvalue(), result

# Import the function directly
from app import get_weather_forecast

print("Testing weather function...")

# Test with New York coordinates and tomorrow's date
output, result = capture_output(get_weather_forecast, 40.7128, -74.0060, '2025-06-17')

print("\n=== Function Output ===")
print(output.strip())
print("\n=== Function Return Value ===")
print(result)
