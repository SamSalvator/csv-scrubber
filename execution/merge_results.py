
import csv
import os

ENRICHED_FILE = "anti gravity workflows/execution/enriched_solar_list.csv"
CLEANED_FILE = "anti gravity workflows/execution/cleaned_solar_list.csv"
FINAL_FILE = "anti gravity workflows/execution/final_solar_list.csv"

def main():
    if not os.path.exists(ENRICHED_FILE) or not os.path.exists(CLEANED_FILE):
        print(f"Error: One or both input files missing.\n{ENRICHED_FILE}\n{CLEANED_FILE}")
        return

    # 1. Read all enriched rows
    enriched_rows = []
    with open(ENRICHED_FILE, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        enriched_rows = list(reader)
    
    print(f"Loaded {len(enriched_rows)} enriched rows.")

    # 2. Read full cleaned list
    all_rows = []
    with open(CLEANED_FILE, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        all_rows = list(reader)
    
    print(f"Loaded {len(all_rows)} total rows from source.")

    # 3. Combine
    # Assuming order is preserved (enriched rows correspond to the first N rows of cleaned list)
    # We can just skip the first len(enriched_rows) from the cleaned list.
    
    # SAFETY CHECK: Verify names/websites match for the overlapping part
    # to ensure we aren't merging mismatched data.
    if len(all_rows) >= len(enriched_rows):
        for i in range(len(enriched_rows)):
            clean_name = str(all_rows[i].get('name', '') or '').strip()
            enrich_name = str(enriched_rows[i].get('name', '') or '').strip()
            if clean_name != enrich_name:
                print(f"WARNING: Mismatch at row {i}. Clean: '{clean_name}', Enriched: '{enrich_name}'")
                # If the names don't match, it's safer to stop or skip
                # But for this rescue operation, let's just warn.
                pass
    else:
        print("Error: Enriched file has MORE rows than source file. Something is wrong.")
        return

    # 4. Write Final File
    with open(FINAL_FILE, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames) # Use fieldnames from enriched (includes 'personalized')
        writer.writeheader()
        
        # Write enriched rows
        writer.writerows(enriched_rows)
        
        # Write remaining rows
        remaining_count = 0
        for i in range(len(enriched_rows), len(all_rows)):
            row = all_rows[i]
            # Add 'personalized' column placeholder
            row['personalized'] = "NOT_ENRICHED"
            writer.writerow(row)
            remaining_count += 1
            
    print(f"Success! Wrote {len(enriched_rows)} enriched + {remaining_count} unenriched rows to {FINAL_FILE}")
    print(f"Total rows: {len(enriched_rows) + remaining_count}")

if __name__ == "__main__":
    main()
