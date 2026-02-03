import csv
import os
import requests
import re
import concurrent.futures
import time
import sys

# Configuration
# Default to checking if a file is passed, else warn.
OUTPUT_SUFFIX = "_CELL_PHONES.csv"
REMOVED_SUFFIX = "_REMOVED_LANDLINES.csv"

# API Config
API_KEY = "Vp5D0Rr0MKBSMlev6rFlVZ6aCW9YDOZelvMVdQGf"
BASE_URL = "https://app.landlineremover.com/api/check-number"

# Throttling
MAX_WORKERS = 20 # Threads

def clean_phone(phone_str):
    """Normalize phone string to digits only."""
    if not phone_str:
        return ""
    return re.sub(r'\D', '', phone_str)

def check_number(row):
    """Check a single row. Returns (status, row, reason/line_type)."""
    # Assuming 'phone' is column index 8 (based on previous inspections of similar files)
    # Header: place_id,name,description,...,phone,...
    # Let's use dict reader for safety.
    
    phone_raw = row.get("phone", "")
    phone_clean = clean_phone(phone_raw)
    
    # Simple validation: Must be 10-11 digits (US)
    if not phone_clean or len(phone_clean) < 10:
        return ("REMOVED", row, f"Invalid/Empty Phone: {phone_raw}")
    
    # Setup API request
    url = f"{BASE_URL}?apikey={API_KEY}&number={phone_clean}"
    
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            # Response: {"status": "success", "data": {"LineType": "Mobile", ...}}
            # Or if error: {"status": "error", ...}
            
            if data.get("status") == "success":
                line_data = data.get("data", {})
                line_type = line_data.get("LineType", "Unknown").lower()
                
                # Check for Mobile/Cell
                if "mobile" in line_type or "cell" in line_type:
                    return ("KEPT", row, line_type)
                else:
                    return ("REMOVED", row, f"LineType: {line_type}")
            else:
                return ("REMOVED", row, f"API Error Payload: {data}")
        else:
            return ("REMOVED", row, f"API HTTP Error: {response.status_code}")
            
    except Exception as e:
        return ("REMOVED", row, f"Request Exception: {str(e)}")


def process_list():
    if len(sys.argv) < 2:
        print("Usage: python3 verify_phone_numbers.py <INPUT_CSV_FILE>")
        return

    input_file = sys.argv[1]
    base_dir = os.getcwd()
    input_path = os.path.join(base_dir, input_file)
    
    if not os.path.exists(input_path):
        print(f"Error: File not found at {input_path}")
        return

    # Derive output names
    base_name = os.path.splitext(input_file)[0]
    output_mobile = f"{base_name}{OUTPUT_SUFFIX}"
    output_removed = f"{base_name}{REMOVED_SUFFIX}"
    
    output_mobile_path = os.path.join(base_dir, output_mobile)
    output_removed_path = os.path.join(base_dir, output_removed)
    
    print(f"Processing: {input_path}")
    print(f"Output Mobile: {output_mobile}")
    print(f"Output Removed: {output_removed}")
    
    rows_to_process = []
    
    try:
        with open(input_path, mode='r', encoding='utf-8') as infile:
            reader = csv.DictReader(infile)
            fieldnames = reader.fieldnames
            rows_to_process = list(reader)
    except Exception as e:
        print(f"Error reading file: {e}")
        return

    print(f"Total Rows: {len(rows_to_process)}")
    print(f"Starting verification with {MAX_WORKERS} threads...")
    
    kept_count = 0
    removed_count = 0
    
    # Prepare output files
    with open(output_mobile_path, mode='w', encoding='utf-8', newline='') as mobile_file, \
         open(output_removed_path, mode='w', encoding='utf-8', newline='') as removed_file:
        
        writer_mobile = csv.DictWriter(mobile_file, fieldnames=fieldnames)
        writer_mobile.writeheader()
        
        # Add 'removal_reason' to removed file headers
        removed_fieldnames = fieldnames + ["removal_reason"]
        writer_removed = csv.DictWriter(removed_file, fieldnames=removed_fieldnames)
        writer_removed.writeheader()
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            # Submit all tasks
            future_to_row = {executor.submit(check_number, row): row for row in rows_to_process}
            
            completed = 0
            total = len(rows_to_process)
            
            for future in concurrent.futures.as_completed(future_to_row):
                completed += 1
                if completed % 100 == 0:
                    print(f"Progress: {completed}/{total} ({(completed/total)*100:.1f}%)")
                
                try:
                    status, row, reason = future.result()
                    
                    if status == "KEPT":
                        kept_count += 1
                        writer_mobile.writerow(row)
                    else:
                        removed_count += 1
                        row["removal_reason"] = reason
                        writer_removed.writerow(row)
                        
                except Exception as exc:
                    print(f"Row generated an exception: {exc}")
                    
    print("-" * 30)
    print("VERIFICATION COMPLETE")
    print(f"Mobile/Cell Kept: {kept_count}")
    print(f"Removed (Landline/Other): {removed_count}")
    print(f"Output File: {output_mobile}")
    print("-" * 30)

if __name__ == "__main__":
    process_list()
