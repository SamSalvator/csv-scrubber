import csv
import os
import sys

# Default file if no argument provided
default_file = "Solar panel installations and maintenance Google Maps screaped - Solar panel installations and maintenance 13k-17k.csv"

if len(sys.argv) > 1:
    full_path = sys.argv[1]
else:
    full_path = os.path.join(os.getcwd(), "execution", default_file)

print(f"Reading file: {full_path}")

try:
    with open(full_path, mode='r', encoding='utf-8') as csvfile:
        # Use csv.reader or DictReader. Let's start with reader to see raw columns
        reader = csv.reader(csvfile)
        
        headers = next(reader)
        print("Headers:")
        for i, h in enumerate(headers):
            print(f"  Col {i} ({chr(65+i)}): {h}")
            
        print("-" * 30)
        print("First 20 Rows (Col B 'Name' | Col C 'Description'):")
        
        for i, row in enumerate(reader):
            if i >= 20:
                break
            
            # Safely get columns, handle potential index errors if rows are short
            col_b = row[1] if len(row) > 1 else "[MISSING]"
            col_c = row[2] if len(row) > 2 else "[MISSING]"
            
            print(f"{i+1}: {col_b} | {col_c}")

except Exception as e:
    print(f"Error reading file: {e}")
