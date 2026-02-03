import csv
import os

# Configuration
INPUT_FILE = "Solar panel installations and maintenance Google Maps screaped - Solar panel installations and maintenance 13k-17k.csv"
OUTPUT_CLEAN = "cleaned_solar_list.csv"
OUTPUT_REMOVED = "removed_rows.csv"

# Logic Keywords
INCLUDE_KEYWORDS = ["solar", "roof", "panel", "energy", "photovoltaic", "inverter"]
EXCLUDE_KEYWORDS = ["electric", "electrical", "electrician"]

def clean_contacts():
    base_dir = os.path.join(os.getcwd(), "execution")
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
            headers = next(reader)
            clean_writer.writerow(headers)
            removed_writer.writerow(headers + ["Removal_Reason"]) # Add reason column

            for row in reader:
                stats["total"] += 1
                
                # Check for empty rows
                if not row:
                    continue

                # robust column access
                name = row[1].lower() if len(row) > 1 else ""
                desc = row[2].lower() if len(row) > 2 else ""
                main_cat = row[13].lower() if len(row) > 13 else ""
                cats = row[14].lower() if len(row) > 14 else ""
                
                # Combine relevant text for searching
                combined_text = f"{name} {desc} {main_cat} {cats}"

                reason = None

                # 1. Exclusion Check (Negative Match)
                # If ANY exclude keyword is found, identify as removal candidate
                matched_exclusion = [kw for kw in EXCLUDE_KEYWORDS if kw in combined_text]
                if matched_exclusion:
                    reason = f"Exclusion match: {', '.join(matched_exclusion)}"

                # 2. Inclusion Check (Positive Match)
                # If NO exclusion, check if it has at least one inclusion keyword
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
        print(f"Error: Input file found at {input_path}")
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
    # Group similar reasons for cleaner output if needed, but simple count is fine
    # Note: "Exclusion match: electric" and "Exclusion match: electric, electrical" are distinct keys
    # Let's just print top 5 frequent reasons to avoid spamming terminal
    sorted_reasons = sorted(stats["reasons"].items(), key=lambda item: item[1], reverse=True)
    for reason, count in sorted_reasons[:10]:
         print(f"  {count}: {reason}")

if __name__ == "__main__":
    clean_contacts()
