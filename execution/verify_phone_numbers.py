import csv
import os
import sys

from dotenv import load_dotenv

import requests
import re
import concurrent.futures
import time

load_dotenv()

# Configuration
OUTPUT_SUFFIX = "_CELL_PHONES.csv"
REMOVED_SUFFIX = "_REMOVED_LANDLINES.csv"

BASE_URL = "https://app.landlineremover.com/api/check-number"
MAX_WORKERS = int(os.environ.get("MAX_WORKERS", "20"))
# Process this many rows at a time to avoid loading 5GB+ files into memory
CHUNK_SIZE = int(os.environ.get("CHUNK_SIZE", "10000"))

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
    
    api_key = os.environ.get("LANDLINEREMOVER_API_KEY")
    if not api_key:
        return ("REMOVED", row, "Set LANDLINEREMOVER_API_KEY in .env")
    url = f"{BASE_URL}?apikey={api_key}&number={phone_clean}"
    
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


def _process_chunk(chunk, fieldnames, removed_fieldnames, writer_mobile, writer_removed,
                  kept_count, removed_count, total_processed, chunk_num, max_workers):
    """Process one chunk of rows with thread pool; write results; return updated counts."""
    total_in_chunk = len(chunk)
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_row = {executor.submit(check_number, row): row for row in chunk}
        for future in concurrent.futures.as_completed(future_to_row):
            try:
                status, row, reason = future.result()
                total_processed += 1
                if status == "KEPT":
                    kept_count += 1
                    writer_mobile.writerow(row)
                else:
                    removed_count += 1
                    row["removal_reason"] = reason
                    writer_removed.writerow(row)
            except Exception as exc:
                print(f"Row exception: {exc}")
    print(f"Chunk {chunk_num}: processed {total_in_chunk} rows (total so far: {total_processed})")
    return kept_count, removed_count, total_processed


def process_list():
    if len(sys.argv) < 2:
        print("Usage: python3 verify_phone_numbers.py <INPUT_CSV_FILE>")
        return

    api_key = os.environ.get("LANDLINEREMOVER_API_KEY")
    if not api_key or not api_key.strip():
        print("Error: Set LANDLINEREMOVER_API_KEY in .env (copy .env.example to .env and add your key).")
        sys.exit(1)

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
    print(f"Chunk size: {CHUNK_SIZE} rows (set CHUNK_SIZE in .env to change)")
    print(f"Workers: {MAX_WORKERS}")

    kept_count = 0
    removed_count = 0
    total_processed = 0

    try:
        with open(input_path, mode='r', encoding='utf-8') as infile, \
             open(output_mobile_path, mode='w', encoding='utf-8', newline='') as mobile_file, \
             open(output_removed_path, mode='w', encoding='utf-8', newline='') as removed_file:
            reader = csv.DictReader(infile)
            fieldnames = reader.fieldnames
            writer_mobile = csv.DictWriter(mobile_file, fieldnames=fieldnames)
            writer_mobile.writeheader()
            removed_fieldnames = fieldnames + ["removal_reason"]
            writer_removed = csv.DictWriter(removed_file, fieldnames=removed_fieldnames)
            writer_removed.writeheader()

            chunk = []
            chunk_num = 0
            for row in reader:
                chunk.append(row)
                if len(chunk) >= CHUNK_SIZE:
                    chunk_num += 1
                    kept_count, removed_count, total_processed = _process_chunk(
                        chunk, fieldnames, removed_fieldnames,
                        writer_mobile, writer_removed,
                        kept_count, removed_count, total_processed,
                        chunk_num, MAX_WORKERS
                    )
                    chunk = []

            if chunk:
                chunk_num += 1
                kept_count, removed_count, total_processed = _process_chunk(
                    chunk, fieldnames, removed_fieldnames,
                    writer_mobile, writer_removed,
                    kept_count, removed_count, total_processed,
                    chunk_num, MAX_WORKERS
                )
    except Exception as e:
        print(f"Error: {e}")
        return

    print("-" * 30)
    print("VERIFICATION COMPLETE")
    print(f"Total rows processed: {total_processed}")
    print(f"Mobile/Cell Kept: {kept_count}")
    print(f"Removed (Landline/Other): {removed_count}")
    print(f"Output File: {output_mobile}")
    print("-" * 30)

if __name__ == "__main__":
    process_list()
