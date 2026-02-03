# SOP: Clean Pest Control List

**Goal:** Filter a Pest Control CSV list to identify companies offering **Disinfecting** services or **Animal Control/Wildlife** services.

**Inputs:**
- A raw CSV file (e.g., `PEST CONTROL 4K-8K.csv`) placed in the root directory.

**Tools:**
1.  `execution/inspect_csv.py` - Check columns.
2.  `execution/clean_pest_control_list.py` - Filter the list.
3.  `execution/audit_removed.py` - Verify removed rows.

**Steps:**

1.  **Setup Input**:
    - Place your CSV file in the root `csv_scrubber/` folder.
    - Open `execution/clean_pest_control_list.py` and update the `INPUT_FILE` variable if needed (default: `PEST CONTROL 4K-8K.csv`).

2.  **Inspect Columns** (Optional):
    - Run: `python3 execution/inspect_csv.py "FILENAME.csv"`
    - Verify column names match expectations.

3.  **Run Cleaning**:
    - Run: `python3 execution/clean_pest_control_list.py`
    - **Outputs**:
        - `cleaned_pest_control_list.csv` (Valid leads)
        - `removed_pest_control_rows.csv` (Rejected leads)

4.  **Audit**:
    - Run: `python3 execution/audit_removed.py` (Note: This tool might need updating to check specific output files, currently defaults to solar removed file).
    - *Action*: Manually inspect `removed_pest_control_rows.csv` if `audit_removed.py` is not flexible.

**Logic Details:**
- **Inclusion Keywords**:
    - **Disinfection**: "disinfect", "sanitiz", "virus", "bacteria"
    - **Animal/Wildlife**: "animal", "wildlife", "trapping", "exclusion", "rodent", "rat", "mouse", "bird", "pigeon", "bat", "raccoon", "skunk", "opossum"
