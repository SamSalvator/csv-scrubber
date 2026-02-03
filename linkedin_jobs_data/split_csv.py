#!/usr/bin/env python3
"""
Split a large CSV file into smaller files with 500 entries each,
keeping the same header in each output file.
"""

import csv
import os

# Input file
input_file = "Linkedin jobs- appointment setter, Cold email specialist,Outbound lead generation.csv"
output_dir = "split_files"

# Create output directory
os.makedirs(output_dir, exist_ok=True)

# Read the input file and split
with open(input_file, 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    header = next(reader)  # Read header
    
    rows_per_file = 500
    file_count = 1
    current_rows = []
    
    for row in reader:
        current_rows.append(row)
        
        if len(current_rows) >= rows_per_file:
            # Write to output file
            output_file = os.path.join(output_dir, f"linkedin_jobs_part_{file_count}.csv")
            with open(output_file, 'w', newline='', encoding='utf-8') as out_f:
                writer = csv.writer(out_f)
                writer.writerow(header)
                writer.writerows(current_rows)
            print(f"Created: {output_file} ({len(current_rows)} rows)")
            file_count += 1
            current_rows = []
    
    # Write any remaining rows
    if current_rows:
        output_file = os.path.join(output_dir, f"linkedin_jobs_part_{file_count}.csv")
        with open(output_file, 'w', newline='', encoding='utf-8') as out_f:
            writer = csv.writer(out_f)
            writer.writerow(header)
            writer.writerows(current_rows)
        print(f"Created: {output_file} ({len(current_rows)} rows)")

print(f"\nDone! Split into {file_count} files in '{output_dir}' directory.")
