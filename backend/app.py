import os
import requests
import json
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, make_response
from flask_cors import CORS
from dotenv import load_dotenv
import pytz
from dateutil import parser
import jwt
from auth import register_user, login_user, token_required, get_current_user
from booking_service import BookingService
import random
import time
from db import Database

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize database
db = Database()
booking_service = BookingService(db)

# API Routes
@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        print(f"Received registration data: {data}")
        
        if not all(k in data for k in ['username', 'email', 'password']):
            return jsonify({'error': 'Missing required fields'}), 400
            
        result = register_user(
            username=data['username'],
            email=data['email'],
            password=data['password'],
            full_name=data.get('full_name')
        )
        
        if 'error' in result[0]:
            return jsonify(result[0]), result[1] if len(result) > 1 else 400
            
        return jsonify(result[0]), result[1]
    except Exception as e:
        print(f"Registration error: {str(e)}")  # Add error logging
        return jsonify({'error': str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        print(f"[Login] Received login request: {data}")
        
        if not all(k in data for k in ['identifier', 'password']):
            print("[Login] Missing required fields")
            return jsonify({'error': 'Missing username or password'}), 400
            
        result = login_user(
            identifier=data['identifier'],
            password=data['password']
        )
        
        print(f"[Login] Login result: {result}")
        
        # Check if result is a tuple (error case) or a dict (success case)
        if isinstance(result, tuple) and len(result) == 2 and 'error' in result[0]:
            return jsonify(result[0]), result[1]
        elif isinstance(result, dict):
            if 'error' in result:
                return jsonify(result), 401
            return jsonify(result)
            
        return jsonify({'error': 'Invalid response from authentication service'}), 500
        
    except Exception as e:
        print(f"[Login] Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/me', methods=['GET'])
@token_required
def get_me(current_user_id):
    result = get_current_user(current_user_id)
    return jsonify(result)

# Bookings endpoints
@app.route('/api/bookings', methods=['GET'])
@token_required
def get_my_bookings(current_user):
    """Get all bookings for the current user"""
    try:
        print("=== Get My Bookings Debug Info ===")
        print("Current user object:", current_user)
        
        if not current_user or 'id' not in current_user:
            error_msg = "Invalid user data in token"
            print(error_msg)
            return jsonify({"error": error_msg}), 400
            
        user_id = current_user['id']
        print(f"Using user_id: {user_id} (type: {type(user_id)})")
        
        # Get bookings from service
        bookings = booking_service.get_user_bookings(user_id)
        
        if isinstance(bookings, dict) and 'error' in bookings:
            error_status = bookings.get('status', 500)
            print(f"Error getting bookings (status {error_status}):", bookings['error'])
            return jsonify(bookings), error_status
            
        print(f"Successfully retrieved {len(bookings) if bookings else 0} bookings")
        return jsonify(bookings or [])
        
    except Exception as e:
        error_msg = f"Unexpected error in get_my_bookings: {str(e)}"
        print("===", error_msg, "===")
        import traceback
        traceback.print_exc()
        return jsonify({"error": error_msg, "status": 500}), 500

@app.route('/api/bookings', methods=['POST'])
@token_required
def create_booking(current_user):
    """Create a new booking"""
    try:
        print("=== Create Booking Debug Info ===")
        print("Current user object:", current_user)
        
        if not current_user or 'id' not in current_user:
            error_msg = "Invalid user data in token"
            print(error_msg)
            return jsonify({"error": error_msg, "status": 400}), 400
            
        user_id = current_user['id']
        print(f"Using user_id: {user_id} (type: {type(user_id)})")
        print("Request headers:", dict(request.headers))
        
        booking_data = request.json
        if not booking_data:
            print("No booking data provided in request")
            return jsonify({"error": "No booking data provided"}), 400
            
        # Validate required fields
        required_fields = [
            'flight_number', 'departure_airport', 'arrival_airport',
            'departure_time', 'arrival_time', 'airline', 'price'
        ]
        
        missing_fields = [field for field in required_fields if field not in booking_data]
        if missing_fields:
            print("Missing required fields:", missing_fields)
            return jsonify({"error": f"Missing required fields: {', '.join(missing_fields)}"}), 400
            
        # Validate data types
        try:
            booking_data['price'] = float(booking_data['price'])
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid price format"}), 400
            
        # Validate dates
        try:
            departure_time = datetime.fromisoformat(booking_data['departure_time'].replace('Z', '+00:00'))
            arrival_time = datetime.fromisoformat(booking_data['arrival_time'].replace('Z', '+00:00'))
            if departure_time >= arrival_time:
                return jsonify({"error": "Departure time must be before arrival time"}), 400
        except ValueError as e:
            return jsonify({"error": f"Invalid date format: {str(e)}"}), 400
            
        # Create booking using the service with the extracted user_id
        print(f"Creating booking for user_id: {user_id}")
        result = booking_service.create_booking(user_id, booking_data)
        
        if 'error' in result:
            error_status = result.get('status', 400)
            print(f"Error creating booking (status {error_status}):", result['error'])
            return jsonify(result), error_status
            
        print("Booking created successfully:", result)
        return jsonify(result), 201
        
    except Exception as e:
        print("Unexpected error in create_booking:", str(e))
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@app.route('/api/bookings/<int:booking_id>', methods=['GET'])
@token_required
def get_booking(current_user_id, booking_id):
    booking = BookingService.get_booking_by_id(booking_id, current_user_id)
    if not booking:
        return jsonify({'error': 'Booking not found'}), 404
    if 'error' in booking:
        return jsonify(booking), 500
    return jsonify(booking)

@app.route('/api/bookings/<int:booking_id>', methods=['DELETE'])
@token_required
def cancel_booking(current_user_id, booking_id):
    result = BookingService.cancel_booking(booking_id, current_user_id)
    if 'error' in result:
        return jsonify(result), result.get('status', 400)
    return jsonify(result)

# In-memory storage for flight bookings (replace with database in production)
flight_bookings = {}

def get_weather_forecast(lat, lon, date_str):
    """Generate realistic weather forecast based on location coordinates and date"""
    print("="*50)
    print(f"[DEBUG] Generating weather for lat={lat}, lon={lon}, date={date_str}")
    
    try:
        # Convert date string to datetime
        try:
            target_date = parser.parse(date_str).date()
            today = datetime.utcnow().date()
            print(f"[DEBUG] Parsed dates - target: {target_date}, today: {today}")
        except Exception as e:
            error_msg = f"Invalid date format: {date_str} - {str(e)}"
            print(f"[ERROR] {error_msg}")
            return {'error': error_msg}
        
        if target_date < today:
            error_msg = 'Cannot get forecast for past dates'
            print(f"[WARNING] {error_msg}")
            return {'error': error_msg}
        
        # Calculate days difference
        days_diff = (target_date - today).days
        print(f"[DEBUG] Days difference: {days_diff}")
        
        if days_diff > 7:
            error_msg = 'Forecast only available for the next 7 days'
            print(f"[WARNING] {error_msg}")
            return {'error': error_msg}
        
        # Generate weather based on location and date
        import hashlib
        import math
        
        # Create a unique seed based on lat, lon, and date
        seed = f"{lat:.2f}_{lon:.2f}_{date_str}"
        seed_hash = int(hashlib.sha256(seed.encode()).hexdigest(), 16) % 1000
        
        # Define climate zones based on latitude and longitude
        # India is roughly between 8.4°N to 37.6°N and 68.7°E to 97.25°E
        is_india = (8.4 <= lat <= 37.6) and (68.7 <= lon <= 97.25)
        is_north_india = is_india and (lat >= 23.5)  # North of Tropic of Cancer
        is_south_india = is_india and (lat < 23.5)    # South of Tropic of Cancer
        
        # Get current month and season
        month = target_date.month
        
        # Define seasons differently for different regions
        if is_india:
            # India has 3 main seasons: Winter (Dec-Feb), Summer (Mar-Jun), Monsoon (Jul-Sep), Post-Monsoon (Oct-Nov)
            if month in [12, 1, 2]:  # Winter
                season = 'winter'
                # Delhi winter: avg 7-21°C, but can go as low as 0°C
                base_temp = 14 - ((lat - 28.6) * 0.3)  # Adjust based on latitude from Delhi
                conditions = ['Clear', 'Partly Cloudy', 'Cloudy', 'Fog', 'Mist', 'Haze']
            elif month in [3, 4, 5, 6]:  # Summer
                season = 'summer'
                # Delhi summer: avg 25-45°C, can go up to 48°C in May-June
                # For mid-June 2025, let's use more moderate temperatures
                if month == 6 and 10 <= target_date.day <= 20:  # Mid-June
                    base_temp = 30 + ((lat - 28.6) * 0.15)  # Slightly cooler for mid-June
                else:
                    base_temp = 35 + ((lat - 28.6) * 0.2)  # Regular summer temp
                conditions = ['Clear', 'Partly Cloudy', 'Dust', 'Haze', 'Thunderstorm']
            elif month in [7, 8, 9]:  # Monsoon
                season = 'monsoon'
                # Delhi monsoon: avg 27-35°C, high humidity
                base_temp = 31 + ((lat - 28.6) * 0.1)
                conditions = ['Rain', 'Thunderstorm', 'Drizzle', 'Cloudy', 'Partly Cloudy']
            else:  # Post-Monsoon (Oct-Nov)
                season = 'post_monsoon'
                # Delhi post-monsoon: avg 15-30°C, pleasant weather
                base_temp = 22.5 + ((lat - 28.6) * 0.15)
                conditions = ['Clear', 'Partly Cloudy', 'Cloudy', 'Haze', 'Fog']
        else:
            # Rest of the world - simplified climate zones
            if -23.5 <= lat <= 23.5:  # Tropical
                base_temp = 28 + (seed_hash % 10)  # 28-38°C
                conditions = ['Clear', 'Partly Cloudy', 'Cloudy', 'Rain', 'Thunderstorm']
            elif 23.5 < lat <= 40 or -40 <= lat < -23.5:  # Subtropical/Temperate
                base_temp = 15 + (seed_hash % 20)  # 15-35°C
                conditions = ['Clear', 'Partly Cloudy', 'Cloudy', 'Rain', 'Drizzle']
            else:  # Polar/Temperate with snow
                base_temp = -10 + (seed_hash % 25)  # -10 to 15°C
                conditions = ['Snow', 'Clear', 'Cloudy', 'Fog', 'Blizzard']
        
        # Select weather condition based on the seed
        condition_idx = seed_hash % len(conditions)
        weather_condition = conditions[condition_idx]
        
        # Temperature adjustments based on condition
        if 'Rain' in weather_condition or 'Drizzle' in weather_condition:
            base_temp -= 3  # Slightly cooler when raining
        elif 'Clear' in weather_condition:
            base_temp += 2  # Slightly warmer when clear
            
        # Add some randomness based on the seed, but more controlled for India
        if is_india:
            if season == 'summer':
                temp_variation = (seed_hash % 8) - 4  # -4 to +4 degree variation in summer
            else:
                temp_variation = (seed_hash % 6) - 3  # -3 to +3 degree variation in other seasons
        else:
            temp_variation = (seed_hash % 10) - 5  # -5 to +5 degree variation for rest of world
            
        temperature = max(0 if is_india else -10, min(45 if is_india else 50, base_temp + temp_variation))
        
        # Generate other weather parameters
        humidity = 40 + (seed_hash % 50)  # 40-90%
        wind_speed = (seed_hash % 25) + 5  # 5-30 km/h
        
        # Adjust parameters based on weather condition
        if any(x in weather_condition for x in ['Rain', 'Drizzle', 'Thunderstorm']):
            humidity = min(95, humidity + 20)
            visibility = 1000 + ((seed_hash % 4000))  # 1000-5000 meters in rain
            pop = 50 + (seed_hash % 40)  # 50-90% chance of precipitation
        elif any(x in weather_condition for x in ['Fog', 'Mist', 'Haze', 'Dust']):
            visibility = 200 + ((seed_hash % 800))  # 200-1000 meters in fog
            humidity = max(70, humidity)
            pop = 10
        elif 'Snow' in weather_condition:
            temperature = min(2, temperature)  # Snow only when it's cold
            visibility = 1000 + ((seed_hash % 4000))  # 1000-5000 meters in snow
            pop = 30 + (seed_hash % 60)  # 30-90% chance of snow
        else:
            visibility = 5000 + ((seed_hash % 15000))  # 5000-20000 meters in clear weather
            pop = 0
            
        # Adjust for Indian cities
        if is_india:
            # No snow in India (except Himalayan regions, but we'll keep it simple)
            if 'Snow' in weather_condition:
                weather_condition = 'Clear'  # Replace snow with clear
                visibility = 8000 + ((seed_hash % 12000))  # Better visibility
                
            # More extreme heat in summer
            if season == 'summer' and weather_condition == 'Clear':
                temperature = max(35, min(48, temperature + 5))  # 35-48°C in Indian summer
                
            # Monsoon adjustments
            if season == 'monsoon' and any(x in weather_condition for x in ['Rain', 'Thunderstorm']):
                humidity = 85 + (seed_hash % 15)  # 85-100% humidity
                wind_speed = 10 + (seed_hash % 20)  # 10-30 km/h
        
        # Generate the result
        result = {
            'temperature': round(temperature, 1),
            'feels_like': round(temperature - (wind_speed * 0.1), 1),  # Wind chill effect
            'humidity': humidity,
            'wind_speed': wind_speed,
            'wind_gust': round(wind_speed * 1.5, 1),
            'weather_condition': weather_condition,
            'description': weather_condition.lower(),
            'visibility': int(visibility),
            'icon': '01d',  # Icon would be determined by condition in a real app
            'clouds': min(100, condition_idx * 10),  # More clouds for higher indices
            'rain': 10 if any(x in weather_condition for x in ['Rain', 'Drizzle', 'Thunderstorm']) else 0,
            'pop': pop  # Probability of precipitation
        }
        
        print(f"[DEBUG] Generated weather data: {json.dumps(result, indent=2)}")
        return result
            
    except Exception as e:
        error_msg = f"Error in get_weather_forecast: {str(e)}"
        print(f"[ERROR] {error_msg}")
        import traceback
        traceback.print_exc()
        return {'error': error_msg}

def format_factors(factors):
    if len(factors) == 1:
        return factors[0]
    elif len(factors) == 2:
        return f'{factors[0]} and {factors[1]}'
    else:
        return f'{", ".join(factors[:-1])}, and {factors[-1]}'

def predict_delay(weather_data):
    """Predict flight delay based on weather conditions with more detailed analysis"""
    if 'error' in weather_data:
        return {
            'delay_risk': 'unknown',
            'message': 'Could not get weather data',
            'confidence': 0,
            'weather_condition': 'Unknown',
            'temperature': 0,
            'risk_factors': ['Weather data unavailable'],
            'risk_score': 0
        }
    
    # Extract weather data with defaults
    weather_condition = weather_data.get('weather_condition', 'Clear').lower()
    wind_speed = weather_data.get('wind_speed', 0)  # in km/h
    visibility = weather_data.get('visibility', 10000)  # in meters
    temperature = weather_data.get('temperature', 20)  # in Celsius
    humidity = weather_data.get('humidity', 50)  # percentage
    
    # Initialize risk factors
    risk_score = 0
    risk_factors = []
    
    # Evaluate weather conditions
    if 'thunderstorm' in weather_condition:
        risk_score += 8
        risk_factors.append('thunderstorms')
    elif 'rain' in weather_condition or 'drizzle' in weather_condition:
        risk_score += 5
        risk_factors.append('rain')
    elif 'snow' in weather_condition or 'sleet' in weather_condition:
        risk_score += 7
        risk_factors.append('snow/ice')
    elif 'fog' in weather_condition or 'mist' in weather_condition or 'haze' in weather_condition:
        risk_score += 6
        risk_factors.append('low visibility')
    
    # Evaluate wind conditions
    if wind_speed > 60:  # km/h
        risk_score += 9
        risk_factors.append(f'strong winds ({wind_speed:.0f} km/h)')
    elif wind_speed > 40:
        risk_score += 6
        risk_factors.append(f'moderate winds ({wind_speed:.0f} km/h)')
    
    # Evaluate visibility
    if visibility < 500:  # meters
        risk_score += 9
        risk_factors.append('very low visibility')
    elif visibility < 1000:
        risk_score += 7
        risk_factors.append('low visibility')
    elif visibility < 3000:
        risk_score += 4
        risk_factors.append('reduced visibility')
    
    # Evaluate temperature extremes
    if temperature > 35 or temperature < -10:
        risk_score += 6
        risk_factors.append(f'extreme temperature ({temperature:.0f}°C)')
    
    # Evaluate humidity (high humidity can cause fog)
    if humidity > 90:
        risk_score += 3
        risk_factors.append('high humidity')
    
    # Add some randomness to simulate real-world conditions
    import random
    risk_score += random.randint(-2, 2)
    risk_score = max(0, min(20, risk_score))  # Keep score between 0-20
    
    # Determine risk level and message
    if risk_score >= 12 or 'thunderstorms' in risk_factors or visibility < 500 or wind_speed > 60:
        risk_level = 'high'
        message = f'High chance of delay due to {format_factors(risk_factors)}. Consider alternative arrangements.'
        confidence = min(95, 70 + len(risk_factors) * 5)
    elif risk_score >= 7:
        risk_level = 'moderate'
        message = f'Possible delay due to {format_factors(risk_factors)}. Arrive at the airport early.'
        confidence = 60 + len(risk_factors) * 3
    else:
        risk_level = 'low'
        message = 'No significant weather-related delays expected.'
        confidence = 90
    
    return {
        'delay_risk': risk_level,
        'message': message,
        'confidence': min(95, max(5, confidence)),  # Keep confidence between 5-95%
        'weather_condition': weather_condition.capitalize(),
        'temperature': temperature,
        'wind_speed': wind_speed,
        'visibility': visibility,
        'humidity': humidity,
        'risk_factors': risk_factors,
        'risk_score': risk_score
    }

# Amadeus API credentials
AMADEUS_API_KEY = os.getenv('AMADEUS_API_KEY')
AMADEUS_API_SECRET = os.getenv('AMADEUS_API_SECRET')
AMADEUS_BASE_URL = os.getenv('AMADEUS_BASE_URL')

# Token cache
access_token = None
token_expiry = 0

# Airport coordinates (simplified - in production, use a proper database)
AIRPORT_COORDS = {
    'DEL': {'lat': 28.5562, 'lon': 77.1000, 'city': 'New Delhi'},
    'BOM': {'lat': 19.0896, 'lon': 72.8656, 'city': 'Mumbai'},
    'BLR': {'lat': 13.1986, 'lon': 77.7066, 'city': 'Bangalore'},
    'MAA': {'lat': 12.9941, 'lon': 80.1707, 'city': 'Chennai'},
    'CCU': {'lat': 22.6543, 'lon': 88.4467, 'city': 'Kolkata'},
    # Add more airports as needed
}

def get_amadeus_token():
    """Get an access token from Amadeus API"""
    global access_token, token_expiry
    
    # Check if we have a valid token
    if access_token and token_expiry > time.time():
        return access_token
    
    # Request new token
    token_url = f"{AMADEUS_BASE_URL}/v1/security/oauth2/token"
    headers = {
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    data = {
        'grant_type': 'client_credentials',
        'client_id': AMADEUS_API_KEY,
        'client_secret': AMADEUS_API_SECRET
    }
    
    print(f"Attempting Amadeus token request with Client ID: {AMADEUS_API_KEY} and Secret: {AMADEUS_API_SECRET[:5]}...") # Log key and a snippet of the secret
    
    try:
        response = requests.post(token_url, headers=headers, data=data)
        response.raise_for_status()
        token_data = response.json()
        
        # Update token cache
        access_token = token_data['access_token']
        token_expiry = time.time() + token_data['expires_in'] - 60  # 60 seconds buffer
        
        return access_token
    except Exception as e:
        print(f"Error getting Amadeus token: {e}")
        return None

@app.route('/api/flights/search', methods=['GET'])
def search_flights():
    """Search for flights using Amadeus Flight Offers API"""
    try:
        origin = request.args.get('origin')
        destination = request.args.get('destination')
        departure_date = request.args.get('departureDate')
        travel_class = request.args.get('travelClass', 'ECONOMY')
        direct_only = request.args.get('directOnly', 'false').lower() == 'true'
        
        if not all([origin, destination, departure_date]):
            return jsonify({
                'error': 'Missing required parameters: origin, destination, and departureDate are required'
            }), 400
        
        token = get_amadeus_token()
        if not token:
            return jsonify({'error': 'Failed to authenticate with Amadeus API'}), 500
        
        # Prepare request to Amadeus API
        headers = {
            'Authorization': f'Bearer {token}'
        }
        
        params = {
            'originLocationCode': origin.upper(),
            'destinationLocationCode': destination.upper(),
            'departureDate': departure_date,
            'adults': '1',
            'travelClass': travel_class.upper(),
            'nonStop': 'true' if direct_only else 'false',
            'currencyCode': 'INR',
            'max': '50'
        }
        
        # Make the API call
        response = requests.get(
            f"{AMADEUS_BASE_URL}/v2/shopping/flight-offers",
            headers=headers,
            params=params
        )
        response.raise_for_status()
        
        # Process and return the response
        return jsonify({
            'success': True,
            'data': response.json()
        })
        
    except requests.exceptions.RequestException as e:
        error_message = str(e)
        if hasattr(e, 'response') and e.response is not None:
            try:
                error_message = e.response.json().get('errors', [{}])[0].get('detail', str(e))
            except:
                error_message = e.response.text or str(e)
        return jsonify({
            'success': False,
            'error': f'Failed to fetch flight data: {error_message}'
        }), 500
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'An unexpected error occurred: {str(e)}'
        }), 500

@app.route('/api/flights/book', methods=['POST'])
def book_flight():
    try:
        data = request.json
        
        # Validate required fields
        required_fields = [
            'flight_number', 'origin', 'destination', 'departure_date',
            'passenger_name', 'airline', 'departure_time', 'arrival_time', 'price'
        ]
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Generate a booking reference
        booking_ref = f'BK{random.randint(100000, 999999)}'
        
        # Get weather forecast for destination
        airport_coords = {
            'DEL': (28.5562, 77.1000),   # Delhi
            'BOM': (19.0896, 72.8656),   # Mumbai
            'BLR': (13.1986, 77.7066),   # Bangalore
            'MAA': (12.9941, 80.1709),   # Chennai
            'CCU': (22.6453, 88.4393),   # Kolkata
            'HYD': (17.2403, 78.4294),   # Hyderabad
            'GOI': (15.3808, 73.8343),   # Goa
            'PNQ': (18.5822, 73.9197),   # Pune
            'COK': (10.1520, 76.4019),   # Kochi
            'TRV': (8.4821, 76.9202)     # Trivandrum
        }
        
        destination = data['destination']
        lat, lon = airport_coords.get(destination, (0, 0))
        
        # Get weather forecast for the departure date
        weather_data = get_weather_forecast(lat, lon, data['departure_date'])
        
        # Predict delay based on weather
        delay_prediction = predict_delay(weather_data)
        
        # Store the booking (in-memory for this example)
        booking = {
            'booking_reference': booking_ref,
            'flight_number': data['flight_number'],
            'airline': data['airline'],
            'origin': data['origin'],
            'destination': data['destination'],
            'departure_date': data['departure_date'],
            'departure_time': data['departure_time'],
            'arrival_time': data['arrival_time'],
            'price': data['price'],
            'passenger_name': data['passenger_name'],
            'booking_date': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S'),
            'status': 'confirmed',
            'delay_prediction': delay_prediction
        }
        
        # Store in memory (replace with database in production)
        if 'bookings' not in globals():
            global bookings
            bookings = {}
        bookings[booking_ref] = booking
        
        return jsonify({
            'success': True,
            'booking_reference': booking_ref,
            'booking': booking,
            'delay_prediction': delay_prediction
        })
        
    except Exception as e:
        print(f"Error in book_flight: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': 'Failed to process booking. Please try again.'
        }), 500

@app.route('/api/flights/delay-prediction', methods=['GET', 'POST'])
@token_required
def get_delay_prediction(current_user):
    """Get delay prediction for a booking or flight"""
    try:
        # Get booking reference from query parameters (GET) or JSON body (POST)
        if request.method == 'GET':
            booking_reference = request.args.get('booking_reference')
        else:  # POST
            data = request.get_json()
            booking_reference = data.get('booking_reference')
            
        if not booking_reference:
            return jsonify({"error": "Booking reference is required"}), 400
        
        print(f"Getting delay prediction for booking: {booking_reference}")
        
        # Get booking details
        booking = booking_service.get_booking_by_reference(booking_reference)
        if not booking:
            print(f"Booking not found for reference: {booking_reference}")
            # Return a default prediction instead of 404
            return jsonify({
                "success": True,
                "prediction": {
                    "delay_risk": "unknown",
                    "message": "No delay information available for this booking",
                    "confidence": 0,
                    "expected_delay": "Unknown"
                }
            })
        
        # Get weather data for departure location
        try:
            # For demo purposes, using a default location
            # In a real app, you would get the airport coordinates from a database
            lat, lon = 40.7128, -74.0060  # Default to NYC
            date_str = booking['departure_time'].split('T')[0]  # Extract date part
            
            weather_data = get_weather_forecast(lat, lon, date_str)
            prediction = predict_delay(weather_data)
            
            # Add expected delay estimation based on risk score
            if prediction['delay_risk'] == 'high':
                prediction['expected_delay'] = '60+ minutes'
            elif prediction['delay_risk'] == 'moderate':
                prediction['expected_delay'] = '30-60 minutes'
            else:
                prediction['expected_delay'] = '0-30 minutes'
            
            return jsonify({
                "success": True,
                "prediction": prediction
            })
                
        except Exception as e:
            print(f"Error getting weather data: {str(e)}")
            # Fallback to default prediction if weather API fails
            prediction = {
                "delay_risk": "unknown",
                "message": "Unable to get delay prediction at this time",
                "confidence": 0,
                "expected_delay": "Unknown"
            }
            return jsonify({"success": True, "prediction": prediction})
            
    except Exception as e:
        print(f"Error in get_delay_prediction: {str(e)}")
        return jsonify({
            "success": False,
            "error": "Failed to get delay prediction"
        }), 500

@app.route('/api/flights/upcoming', methods=['GET'])
def get_upcoming_flights():
    """Get all upcoming flights in the next 3 days"""
    try:
        # Check if we have any bookings
        if 'bookings' not in globals() or not bookings:
            return jsonify({
                'success': True,
                'count': 0,
                'flights': []
            })
            
        upcoming_flights = []
        today = datetime.utcnow().date()
        three_days_later = today + timedelta(days=3)
        
        # Get all bookings in the next 3 days
        for booking_ref, booking in bookings.items():
            try:
                # Skip if booking doesn't have required fields
                if 'departure_date' not in booking:
                    continue
                    
                # Parse departure date (handle different date formats)
                try:
                    booking_date = parser.parse(booking['departure_date']).date()
                except (ValueError, TypeError):
                    continue
                
                # Check if flight is in the next 3 days
                if today <= booking_date <= three_days_later:
                    flight_info = {
                        'booking_reference': booking_ref,
                        'flight_number': booking.get('flight_number', 'N/A'),
                        'airline': booking.get('airline', 'Unknown Airline'),
                        'origin': booking.get('origin', 'N/A'),
                        'destination': booking.get('destination', 'N/A'),
                        'departure_date': booking_date.strftime('%Y-%m-%d'),
                        'departure_time': booking.get('departure_time', '--:--'),
                        'passenger_name': booking.get('passenger_name', 'Unknown Passenger'),
                        'status': booking.get('status', 'confirmed')
                    }
                    
                    # Include delay prediction if available
                    if 'delay_prediction' in booking and booking['delay_prediction']:
                        flight_info['delay_prediction'] = booking['delay_prediction']
                    
                    upcoming_flights.append(flight_info)
                    
            except Exception as e:
                print(f"Error processing booking {booking_ref}: {str(e)}")
                continue
        
        # Sort flights by departure date and time
        upcoming_flights.sort(key=lambda x: (
            x['departure_date'],
            x.get('departure_time', '23:59')
        ))
        
        return jsonify({
            'success': True,
            'count': len(upcoming_flights),
            'flights': upcoming_flights,
            'last_updated': datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
        })
        
    except Exception as e:
        print(f"Error in get_upcoming_flights: {str(e)}")
        import traceback
        traceback.print_exc()
        
        # Return empty list on error to prevent frontend issues
        return jsonify({
            'success': True,
            'count': 0,
            'flights': [],
            'error': 'Error retrieving flights',
            'last_updated': datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
        })

@app.route('/api/airports/autocomplete', methods=['GET'])
def airport_autocomplete():
    """Autocomplete airport search with improved error handling and response formatting"""
    try:
        query = request.args.get('query', '').strip()
        
        if not query:
            return jsonify({
                'success': True,
                'data': []
            })
        
        # Get Amadeus access token
        token = get_amadeus_token()
        if not token:
            return jsonify({
                'success': False,
                'error': 'Failed to authenticate with Amadeus API',
                'data': []
            }), 500
        
        # Prepare request to Amadeus API
        headers = {
            'Authorization': f'Bearer {token}',
            'Accept': 'application/json'  # Changed from application/vnd.amadeus+json
        }
        
        # Search parameters
        params = {
            'subType': 'AIRPORT',
            'keyword': query,
            'page[limit]': '10',
            'view': 'LIGHT'
        }
        
        # Try searching by IATA code first
        params_code = {
            'subType': 'AIRPORT',
            'keyword': query.upper(),
            'page[limit]': '5',
            'view': 'LIGHT'
        }
        
        # Then try searching by name/city
        params_name = {
            'subType': 'AIRPORT',
            'keyword': query,
            'page[limit]': '5',
            'view': 'LIGHT'
        }
        
        airports = []
        processed_codes = set()
        
        def process_airport(location):
            """Helper to process and add airport to results"""
            if 'iataCode' in location and 'name' in location and 'address' in location:
                code = location['iataCode']
                if code not in processed_codes:  # Avoid duplicates
                    processed_codes.add(code)
                    return {
                        'code': code,
                        'name': location['name'],
                        'city': location.get('address', {}).get('cityName', ''),
                        'country': location.get('address', {}).get('countryName', ''),
                        'fullName': f"{location['name']} ({code})",
                        'matchType': 'exact' if query.upper() == code else 'partial'
                    }
            return None
        
        # Search by IATA code first
        try:
            response = requests.get(
                f"{AMADEUS_BASE_URL}/v1/reference-data/locations",
                headers=headers,
                params=params_code,
                timeout=5
            )
            response.raise_for_status()
            
            if 'data' in response.json():
                for location in response.json()['data']:
                    if airport := process_airport(location):
                        airports.append(airport)
        except Exception as e:
            print(f"Warning: Error in IATA code search: {str(e)}")
        
        # If no results from IATA search or query is longer than 2 chars, search by name/city
        if len(airports) < 5 and len(query) > 2:
            try:
                response = requests.get(
                    f"{AMADEUS_BASE_URL}/v1/reference-data/locations",
                    headers=headers,
                    params=params_name,
                    timeout=5
                )
                response.raise_for_status()
                
                if 'data' in response.json():
                    for location in response.json()['data']:
                        if airport := process_airport(location):
                            airports.append(airport)
                            if len(airports) >= 10:  # Limit total results
                                break
            except Exception as e:
                print(f"Warning: Error in name search: {str(e)}")
        
        # Sort results: exact matches first, then by relevance
        airports.sort(key=lambda x: (x['matchType'] != 'exact', x['code'].upper() == query.upper(), x['name']))
        
        return jsonify({
            'success': True,
            'data': airports[:10]  # Return max 10 results
        })
        
    except requests.exceptions.RequestException as e:
        error_message = str(e)
        if hasattr(e, 'response') and e.response is not None:
            try:
                error_data = e.response.json()
                error_message = error_data.get('errors', [{}])[0].get('detail', str(e))
                print(f"Amadeus API Error: {error_message}")
            except:
                error_message = e.response.text or str(e)
        
        # Fallback to local airport data if API fails
        print("Falling back to local airport data due to API error")
        return jsonify({
            'success': True,
            'data': get_local_airports(query)[:10]
        })
        
    except Exception as e:
        print(f"Unexpected error in airport_autocomplete: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'An unexpected error occurred while searching for airports',
            'details': str(e) if app.debug else None
        }), 500

def get_local_airports(query):
    """Fallback local airport data if API is unavailable"""
    # Common Indian airports as fallback
    indian_airports = [
        {
            'code': 'DEL',
            'name': 'Indira Gandhi International Airport',
            'city': 'New Delhi',
            'country': 'India',
            'fullName': 'Indira Gandhi International Airport (DEL)',
            'matchType': 'local'
        },
        {
            'code': 'BOM',
            'name': 'Chhatrapati Shivaji Maharaj International Airport',
            'city': 'Mumbai',
            'country': 'India',
            'fullName': 'Chhatrapati Shivaji Maharaj International Airport (BOM)',
            'matchType': 'local'
        },
        # Add more common airports as needed
    ]
    
    if not query:
        return indian_airports
    
    query = query.lower()
    return [
        airport for airport in indian_airports
        if (query in airport['code'].lower() or
            query in airport['name'].lower() or
            query in airport['city'].lower() or
            query in airport['country'].lower())
    ]

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'service': 'AeroPath Voyage Finder API'
    })

@app.route('/api/public/delay-prediction', methods=['GET'])
def public_delay_prediction():
    """Get delay prediction without authentication"""
    try:
        # Get parameters from query string
        origin_lat = request.args.get('origin_lat', type=float)
        origin_lon = request.args.get('origin_lon', type=float)
        date_str = request.args.get('date')
        
        # Validate parameters
        if not all([origin_lat, origin_lon, date_str]):
            return jsonify({
                'success': False,
                'error': 'Missing required parameters: origin_lat, origin_lon, date'
            }), 400
            
        # Get weather data for origin only
        origin_weather = get_weather_forecast(origin_lat, origin_lon, date_str)
        
        # If there's an error in weather data, return it
        if 'error' in origin_weather:
            return jsonify({
                'success': False,
                'error': f"Weather error: {origin_weather['error']}"
            }), 500
            
        # Get prediction for origin only
        prediction = predict_delay(origin_weather)
        
        # Add weather and temperature to the prediction
        prediction.update({
            'weather_condition': origin_weather.get('weather_condition', 'Unknown'),
            'temperature': origin_weather.get('temperature', 0)
        })
        
        # Add expected delay estimation based on risk score
        if prediction['delay_risk'] == 'high':
            prediction['expected_delay'] = '60+ minutes'
        elif prediction['delay_risk'] == 'moderate':
            prediction['expected_delay'] = '30-60 minutes'
        else:
            prediction['expected_delay'] = '0-30 minutes'
        
        return jsonify({
            'success': True,
            'prediction': prediction,
            'location': {
                'lat': origin_lat,
                'lon': origin_lon
            },
            'date': date_str
        })
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/test-weather', methods=['GET'])
def test_weather():
    """Test endpoint for the weather function"""
    try:
        # Test with New York coordinates and tomorrow's date
        lat = 40.7128
        lon = -74.0060
        date_str = (datetime.utcnow() + timedelta(days=1)).strftime('%Y-%m-%d')
        
        print(f"Testing weather function with lat={lat}, lon={lon}, date={date_str}")
        result = get_weather_forecast(lat, lon, date_str)
        print(f"Weather function returned: {result}")
        
        return jsonify({
            "status": "success",
            "test_data": {
                "lat": lat,
                "lon": lon,
                "date": date_str
            },
            "result": result
        })
    except Exception as e:
        import traceback
        error_msg = f"Error testing weather function: {str(e)}\n{traceback.format_exc()}"
        print(error_msg)
        return jsonify({
            "status": "error",
            "error": error_msg
        }), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
