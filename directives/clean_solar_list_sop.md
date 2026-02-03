# SOP: Clean Solar List

**Goal:** Filter a CSV contact list to separate valid Solar/Roofing companies from irrelevant ones (e.g., Electrical services).

**Inputs:**
- A raw CSV file placed in the root directory.

**Tools:**
1.  `execution/inspect_csv.py` - Check columns.
2.  `execution/clean_solar_list.py` - Filter the list.
3.  `execution/audit_removed.py` - Verify removed rows.

**Steps:**

1.  **Setup Input**:
    - Place your CSV file in the root `csv_scrubber/` folder.
    - Open `execution/clean_solar_list.py` and update the `INPUT_FILE` variable to match your filename.

2.  **Inspect Columns** (Optional):
    - Run: `python3 execution/inspect_csv.py`
    - Verify column names match expectations.

3.  **Run Cleaning**:
    - Run: `python3 execution/clean_solar_list.py`
    - **Outputs**:
        - `cleaned_solar_list.csv` (Valid leads)
        - `removed_rows.csv` (Rejected leads)

4.  **Audit**:
    - Run: `python3 execution/audit_removed.py`
    - Check if good leads were accidentally removed.
    - If "No relevant keywords found" is seen on a valid lead, update `INCLUDE_KEYWORDS` in `execution/clean_solar_list.py`.

**Logic Details:**
- **Excluded Keywords**: "electric", "electrical", "electrician"
- **Included Keywords**: "solar", "roof", "panel", "energy", "photovoltaic", "inverter"
