import requests
import json
from datetime import datetime

def test_flight_search():
    print("Testing Amadeus Flight Offers API...\n")
    
    # API endpoint
    url = "https://test.api.amadeus.com/v1/reference-data/airlines"
    
    # Headers with authentication
    headers = {
        "Authorization": "Bearer 2guAWSatjWJTiLBc6PdzGV9n8THG",
        "Accept": "application/vnd.amadeus+json"
    }
    
    # Simple test parameters
    params = {
        "airlineCodes": "AI"  # Air India
    }
    
    try:
        print(f"Making test request to: {url}")
        print(f"With params: {params}\n")
        
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        
        print("✅ Success! Response:")
        print(json.dumps(response.json(), indent=2))
        
    except Exception as e:
        print("\n❌ Error:")
        print(f"Type: {type(e).__name__}")
        print(f"Error: {str(e)}")
        
        if hasattr(e, 'response') and e.response is not None:
            print(f"\nResponse Status: {e.response.status_code}")
            try:
                print("Response Body:", json.dumps(e.response.json(), indent=2))
            except:
                print("Response Text:", e.response.text)

if __name__ == "__main__":
    test_flight_search()
