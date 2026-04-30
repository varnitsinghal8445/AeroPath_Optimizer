import requests
import json
from datetime import datetime, timedelta

def search_flights():
    # API endpoint
    url = "https://test.api.amadeus.com/v2/shopping/flight-offers"
    
    # Headers with authentication
    headers = {
        "Authorization": "Bearer 2guAWSatjWJTiLBc6PdzGV9n8THG",
        "Content-Type": "application/vnd.amadeus+json"
    }
    
    # Query parameters
    params = {
        "originLocationCode": "DEL",
        "destinationLocationCode": "BOM",
        "departureDate": (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d"),  # 1 week from now
        "adults": 1,
        "max": 5  # Limit to 5 results for testing
    }
    
    try:
        print(f"Searching for flights from DEL to BOM on {params['departureDate']}...\n")
        
        # Make the request
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()  # Raise an exception for HTTP errors
        
        # Parse and pretty print the response
        data = response.json()
        
        # Save full response to file
        with open('flight_search_results.json', 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"✅ Success! Response saved to flight_search_results.json\n")
        
        # Print a summary of the results
        if 'data' in data and len(data['data']) > 0:
            print(f"Found {len(data['data'])} flight offers:\n")
            
            for i, offer in enumerate(data['data'], 1):
                first_segment = offer['itineraries'][0]['segments'][0]
                last_segment = offer['itineraries'][0]['segments'][-1]
                
                print(f"{i}. {first_segment['carrierCode']}{first_segment['number']}")
                print(f"   Depart: {first_segment['departure']['iataCode']} at {first_segment['departure']['at']}")
                print(f"   Arrive: {last_segment['arrival']['iataCode']} at {last_segment['arrival']['at']}")
                print(f"   Duration: {offer['itineraries'][0]['duration']}")
                print(f"   Price: {offer['price']['total']} {offer['price']['currency']}\n")
        else:
            print("No flight offers found.")
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error making request: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Status Code: {e.response.status_code}")
            try:
                print(f"Response: {json.dumps(e.response.json(), indent=2)}")
            except:
                print(f"Response: {e.response.text}")

if __name__ == "__main__":
    search_flights()
