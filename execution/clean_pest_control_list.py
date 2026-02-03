import csv
import os

# Configuration
INPUT_FILE = "PEST CONTROL 28K- BYOND.csv"
OUTPUT_CLEAN = "cleaned_pest_control_list.csv"
OUTPUT_REMOVED = "removed_pest_control_rows.csv"

# Logic Keywords
# Goal: Standard Pest Control. EXCLUDE Animal Control/Wildlife.
# User instruction: "NO. WE HAD TO REMOVE ANIMAL CONTROL."
INCLUDE_KEYWORDS = [
    "pest", "termite", "bug", "insect", "extermin", "ant", "spider", "roach", "cockroach", 
    "flea", "tick", "mosquito", "wasp", "bee", "hornet", "bed bug", "fumigat", "spray",
    "mice", "mouse", "rat", "rodent" # These are often general pest control too.
]

EXCLUDE_KEYWORDS = [
    "wildlife", "trapping", "exclusion", 
    "gopher", "squirrel", "raccoon", "skunk", "opossum", "armadillo",
    "bat", "snake", "coyote",
    "dead animal", "attic cleanup",
    "humane", "rescue", "rehab", "wrangler"
]

def clean_contacts():
    base_dir = os.path.join(os.getcwd(), "execution")
    # For flexibility, check root if not in execution, but the SOP says files in root.
    # The script is in execution/, input file is in root (../)
    # Actually, looking at clean_solar_list, it expects input in execution base_dir?
    # No, clean_solar_list had: input_path = os.path.join(base_dir, INPUT_FILE)
    # But files are in root.
    # The refactor moved scripts to execution/ but files are in root.
    # So input path should be os.path.join(os.getcwd(), INPUT_FILE) if running from root.
    # OR os.path.join(os.path.dirname(os.getcwd()), INPUT_FILE) if running from execution.
    
    # Assuming running from root: python3 execution/clean_pest_control_list.py
    # os.getcwd() = root
    
    input_path = os.path.join(os.getcwd(), INPUT_FILE)
    output_clean_path = os.path.join(os.getcwd(), OUTPUT_CLEAN)
    output_removed_path = os.path.join(os.getcwd(), OUTPUT_REMOVED)

    print(f"Processing file: {input_path}")

    stats = {
        "total": 0,
        "kept": 0,
        "removed": 0,
        "reasons": {}
    }

    try:
        with open(input_path, mode='r', encoding='utf-8') as infile, \
             open(output_clean_path, mode='w', encoding='utf-8', newline='') as clean_file, \
             open(output_removed_path, mode='w', encoding='utf-8', newline='') as removed_file:

            reader = csv.reader(infile)
            clean_writer = csv.writer(clean_file)
            removed_writer = csv.writer(removed_file)

            # Handle headers
            try:
                headers = next(reader)
                clean_writer.writerow(headers)
                removed_writer.writerow(headers + ["Removal_Reason"]) # Add reason column
            except StopIteration:
                print("Error: File matches empty.")
                return

            for row in reader:
                stats["total"] += 1
                
                # Check for empty rows
                if not row:
                    continue

                # robust column access based on inspection
                # Col 1: Name, Col 2: Desc, Col 13: Main Cat, Col 14: Categories
                # Col 19: Review Keywords
                name = row[1].lower() if len(row) > 1 else ""
                desc = row[2].lower() if len(row) > 2 else ""
                main_cat = row[13].lower() if len(row) > 13 else ""
                cats = row[14].lower() if len(row) > 14 else ""
                reviews = row[19].lower() if len(row) > 19 else "" # review_keywords
                
                # Combine relevant text for searching
                combined_text = f"{name} {desc} {main_cat} {cats} {reviews}"

                reason = None

                # 1. Exclusion Check (Negative Match)
                if EXCLUDE_KEYWORDS:
                    matched_exclusion = [kw for kw in EXCLUDE_KEYWORDS if kw in combined_text]
                    if matched_exclusion:
                        reason = f"Exclusion match: {', '.join(matched_exclusion)}"

                # 2. Inclusion Check (Positive Match)
                if not reason:
                    matched_inclusion = [kw for kw in INCLUDE_KEYWORDS if kw in combined_text]
                    if not matched_inclusion:
                        reason = "No relevant keywords found"

                if reason:
                    stats["removed"] += 1
                    removed_writer.writerow(row + [reason])
                    stats["reasons"][reason] = stats["reasons"].get(reason, 0) + 1
                else:
                    stats["kept"] += 1
                    clean_writer.writerow(row)

    except FileNotFoundError:
        print(f"Error: Input file not found at {input_path}")
        return
    except Exception as e:
        print(f"An error occurred: {e}")
        return

    print("-" * 30)
    print("FINISHED")
    print(f"Total Rows Processed: {stats['total']}")
    print(f"Rows Kept: {stats['kept']}")
    print(f"Rows Removed: {stats['removed']}")
    print("-" * 30)
    print("Removal Reasons Breakdown:")
    sorted_reasons = sorted(stats["reasons"].items(), key=lambda item: item[1], reverse=True)
    for reason, count in sorted_reasons[:10]:
         print(f"  {count}: {reason}")

if __name__ == "__main__":
    clean_contacts()
