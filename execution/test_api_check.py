import os
import sys

from dotenv import load_dotenv

import requests
import json

load_dotenv()

BASE_URL = "https://app.landlineremover.com/api/check-number"
TEST_NUMBER = "2025550100"  # Dummy

def test_connection():
    api_key = os.environ.get("LANDLINEREMOVER_API_KEY")
    if not api_key or not api_key.strip():
        print("Error: Set LANDLINEREMOVER_API_KEY in .env (copy .env.example to .env and add your key).")
        sys.exit(1)
    url = f"{BASE_URL}?apikey={api_key}&number={TEST_NUMBER}"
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
