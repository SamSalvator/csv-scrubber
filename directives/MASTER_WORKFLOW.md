# MASTER SOP: Clean & Verify Contact Lists

This guide explains how to clean a new CSV list (remove unwanted companies) and verify phone numbers (keep only Mobile/Cell) using the `csv_scrubber` toolkit.

## Prerequisites
1.  **Input File**: A raw CSV file (e.g., `New_List.csv`) placed in the `csv_scrubber/` folder.
2.  **Tools**:
    - `execution/clean_list_template.py` (For filtering companies)
    - `execution/verify_phone_numbers.py` (For verifying cell phones)

---

## Step 1: Clean the Companies (Filter by Keywords)

1.  **Open** `execution/clean_list_template.py` in your editor.
2.  **Update Configuration**:
    - Change `INPUT_FILE` to match your filename (e.g., `"New_List.csv"`).
    - Update `INCLUDE_KEYWORDS` (words you WANT, e.g., `"pest", "termite"`).
    - Update `EXCLUDE_KEYWORDS` (words you DO NOT WANT, e.g., `"wildlife", "animal"`).
3.  **Run the Script**:
    ```bash
    python3 execution/clean_list_template.py
    ```
4.  **Check Results**:
    - `cleaned_list.csv`: The kept rows.
    - `removed_rows.csv`: The removed rows (audit this to ensure accuracy).

---

## Step 2: Verify Phone Numbers (Keep Cell Phones Only)

1.  **Run the Verifier** on your cleaned list.
    - Replace `cleaned_list.csv` with your actual filename if you renamed it.
    ```bash
    python3 execution/verify_phone_numbers.py "cleaned_list.csv"
    ```

2.  **Wait for Processing**:
    - Speed: ~2000 numbers every 10 minutes.
    - Progress will be shown in the terminal.

3.  **Get Final File**:
    - The script will create a file ending in `_CELL_PHONES.csv` (e.g., `cleaned_list_CELL_PHONES.csv`).
    - **This is your final, verified file ready for upload.**

---

## Troubleshooting
- **File Not Found**: Ensure your terminal is in the `csv_scrubber` directory (`cd csv_scrubber`) and the filename matches exactly.
- **API Error**: Check your credits on LandlineRemover.com or ensure the API key is valid in `verify_phone_numbers.py`.
