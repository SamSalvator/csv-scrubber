import csv
import os
import re
import sys
import time
import argparse
import concurrent.futures
import threading

from dotenv import load_dotenv

import requests

load_dotenv()

# Configuration
BASE_URL = "https://app.landlineremover.com/api/check-number"
INPUT_FILE = "Google scraped   for OC growth - HVAC 13K.csv"
OUTPUT_FILE = "Google scraped   for OC growth - HVAC 13K VERIFIED CELL PHONES.csv"
MAX_WORKERS = int(os.environ.get("MAX_WORKERS", "20"))

def clean_phone_number(phone):
    """
    Cleans phone number string to basic digits.
    """
    if not phone:
        return None
    # Remove everything except digits
    cleaned = re.sub(r'\D', '', str(phone))
    return cleaned

def check_number(phone_number, retries=3):
    """
    Checks a phone number against the Landline Remover API.
    Returns the classification (e.g., 'Cell Phone', 'Landline', 'VoIP') or None if error.
    """
    api_key = os.environ.get("LANDLINEREMOVER_API_KEY")
    if not api_key:
        return None
    url = BASE_URL
    params = {
        'apikey': api_key,
        'number': phone_number
    }
    
    for attempt in range(retries):
        try:
            response = requests.get(url, params=params, timeout=30)
            if response.status_code == 200:
                try:
                    data = response.json()
                    return data
                except ValueError:
                    return response.text 
            elif response.status_code == 429: # Rate limit
                time.sleep(5)
                continue
            else:
                return None
        except requests.exceptions.RequestException:
            time.sleep(2)
            continue
            
    return None

def is_cell_phone(api_response):
    """
    Determines if the response indicates a cell phone.
    """
    if not api_response:
        return False
    
    if isinstance(api_response, dict):
        data = api_response.get('data')
        if isinstance(data, dict):
            line_type = data.get('LineType', '').lower()
            if 'mobile' in line_type or 'cell' in line_type:
                return True
        
        # Fallback
        line_type = api_response.get('type', '').lower() 
        if 'mobile' in line_type or 'cell' in line_type:
            return True
            
    return False

def process_row(row):
    """
    Process a single row: clean phone, check API, determine if cell phone.
    Returns the row if it's a cell phone, else None.
    """
    raw_phone = row.get('phone', '')
    cleaned_phone = clean_phone_number(raw_phone)
    
    if not cleaned_phone:
        return None, False
        
    api_response = check_number(cleaned_phone)
    if is_cell_phone(api_response):
        return row, True
    
    return None, True # True means we processed it, even if filtered out

def main():
    if not os.environ.get("LANDLINEREMOVER_API_KEY") or not os.environ.get("LANDLINEREMOVER_API_KEY").strip():
        print("Error: Set LANDLINEREMOVER_API_KEY in .env (copy .env.example to .env and add your key).")
        sys.exit(1)

    parser = argparse.ArgumentParser(description="Verify phone numbers in CSV.")
    parser.add_argument("--test-limit", type=int, default=0, help="Number of rows to test.")
    args = parser.parse_args()

    print(f"Loading {INPUT_FILE}...")
    if not os.path.exists(INPUT_FILE):
        print(f"File not found: {INPUT_FILE}")
        return

    # Read CSV
    with open(INPUT_FILE, mode='r', encoding='utf-8', errors='replace') as infile:
        reader = csv.DictReader(infile)
        fieldnames = reader.fieldnames
        if 'phone' not in fieldnames:
            print("Error: 'phone' column not found.")
            return
        rows = list(reader)

    # Subset for testing
    if args.test_limit > 0:
        rows = rows[:args.test_limit]
    
    total_rows = len(rows)
    print(f"Total rows to process: {total_rows} with {MAX_WORKERS} threads.")
    
    verified_rows = []
    processed_count = 0
    lock = threading.Lock()
    
    start_time = time.time()
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        # Map rows to futures
        future_to_row = {executor.submit(process_row, row): row for row in rows}
        
        for future in concurrent.futures.as_completed(future_to_row):
            result_row, processed = future.result()
            
            with lock:
                processed_count += 1
                if result_row:
                    verified_rows.append(result_row)
                
                if processed_count % 100 == 0:
                    elapsed = time.time() - start_time
                    rate = processed_count / elapsed if elapsed > 0 else 0
                    print(f"Progress: {processed_count}/{total_rows} ({processed_count/total_rows:.1%}) - Found: {len(verified_rows)} - Rate: {rate:.1f} req/s")

    print(f"Verification complete. Found {len(verified_rows)} cell phones.")
    
    if verified_rows:
        with open(OUTPUT_FILE, mode='w', encoding='utf-8', newline='') as outfile:
            writer = csv.DictWriter(outfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(verified_rows)
        print(f"Saved to {OUTPUT_FILE}")
    else:
        print("No cell phones found.")

if __name__ == "__main__":
    main()
