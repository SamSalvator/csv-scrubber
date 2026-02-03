import csv
import os

# ------------------------------------------------------------------------------
# CONFIGURATION
# ------------------------------------------------------------------------------
# Update these for each new list
INPUT_FILE = "INPUT_FILENAME.csv"  # Place file in csv_scrubber/ root
OUTPUT_CLEAN = "cleaned_list.csv"
OUTPUT_REMOVED = "removed_rows.csv"

# ------------------------------------------------------------------------------
# FILTERING LOGIC
# ------------------------------------------------------------------------------

# Keywords to INCLUDE (Keep rows matching ANY of these)
# Leave empty to keep everything unless excluded.
INCLUDE_KEYWORDS = [
    # "pest", "termite", "bug", "standard keyword 1", ...
]

# Keywords to EXCLUDE (Remove rows matching ANY of these)
EXCLUDE_KEYWORDS = [
    # "wildlife", "animal", "bad keyword 1", ...
]

# ------------------------------------------------------------------------------
# SCRIPT
# ------------------------------------------------------------------------------
def clean_contacts():
    base_dir = os.path.join(os.getcwd()) # Assuming running from root
    
    # Check if arguments passed (optional: you can make this CLI-driven too)
    # For now, simplistic config editing is fine for non-dev users.
    
    input_path = os.path.join(base_dir, INPUT_FILE)
    output_clean_path = os.path.join(base_dir, OUTPUT_CLEAN)
    output_removed_path = os.path.join(base_dir, OUTPUT_REMOVED)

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
                removed_writer.writerow(headers + ["Removal_Reason"])
            except StopIteration:
                print("Error: File is empty.")
                return

            for row in reader:
                stats["total"] += 1
                
                if not row: continue

                # Adjust column indices based on your CSV structure
                # Typically: Name(1), Desc(2), MainCat(13), Cats(14), Reviews(19)
                try:
                    name = row[1].lower() if len(row) > 1 else ""
                    desc = row[2].lower() if len(row) > 2 else ""
                    main_cat = row[13].lower() if len(row) > 13 else ""
                    cats = row[14].lower() if len(row) > 14 else ""
                    reviews = row[19].lower() if len(row) > 19 else ""
                except IndexError:
                    # Fallback for different CSV formats
                    name = str(row).lower()
                    desc = ""
                    main_cat = ""
                    cats = ""
                    reviews = ""

                combined_text = f"{name} {desc} {main_cat} {cats} {reviews}"

                reason = None

                # 1. Exclusion Check
                if EXCLUDE_KEYWORDS:
                    matched_exclusion = [kw for kw in EXCLUDE_KEYWORDS if kw in combined_text]
                    if matched_exclusion:
                        reason = f"Exclusion match: {', '.join(matched_exclusion)}"

                # 2. Inclusion Check (only if inclusions are defined)
                if not reason and INCLUDE_KEYWORDS:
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
    print(f"Total Rows: {stats['total']}")
    print(f"Kept: {stats['kept']}")
    print(f"Removed: {stats['removed']}")
    print("-" * 30)
    print("Top Removal Reasons:")
    sorted_reasons = sorted(stats["reasons"].items(), key=lambda item: item[1], reverse=True)
    for reason, count in sorted_reasons[:10]:
         print(f"  {count}: {reason}")

if __name__ == "__main__":
    clean_contacts()
