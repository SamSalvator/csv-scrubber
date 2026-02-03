import csv
import os

file_path = "removed_pest_control_rows.csv"
full_path = os.path.join(os.getcwd(), file_path)

print(f"Reading removed rows from: {full_path}")

try:
    with open(full_path, mode='r', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile)
        headers = next(reader)
        # print("Headers:", headers) 
        
        # indices for Name (1), Desc (2), Reason (last)
        reason_idx = len(headers) - 1
        
        print("-" * 30)
        print("First 20 REMOVED Rows (Name | Reason):")
        
        for i, row in enumerate(reader):
            if i >= 20:
                break
            
            name = row[1] if len(row) > 1 else ""
            reason = row[reason_idx] if len(row) > reason_idx else "Unknown"
            print(f"{i+1}: {name} -> {reason}")

except Exception as e:
    print(f"Error reading file: {e}")
