import requests
import json

API_KEY = "Vp5D0Rr0MKBSMlev6rFlVZ6aCW9YDOZelvMVdQGf"
BASE_URL = "https://app.landlineremover.com/api/check-number"

TEST_NUMBER = "2025550100" # Dummy

def test_connection():
    # Construct URL with params as shown in screenshot
    url = f"{BASE_URL}?apikey={API_KEY}&number={TEST_NUMBER}"
    print(f"Testing URL: {url}")
    
    try:
        response = requests.get(url, timeout=10)
        print(f"Status: {response.status_code}")
        print("Response Raw:", response.text)
        try:
            print("Response JSON:", response.json())
        except:
            pass
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_connection()
