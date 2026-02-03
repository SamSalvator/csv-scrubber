# CSV Scrubbing Toolkit (Mac)

Clean and verify your contact lists: filter by keywords and keep only cell phone numbers.

---

## What you need

- **A Mac** with **Python** installed.

**Check if Python is installed:**  
Open **Terminal** (search “Terminal” in Spotlight, or go to Applications → Utilities → Terminal). Type:

```bash
python3 --version
```

You should see something like `Python 3.10.x`. If you see “command not found,” install Python from [python.org/downloads](https://www.python.org/downloads/) (pick “macOS” and follow the installer).

---

## One-time setup

Do these steps once. After that, you only need to put your CSV in the folder and run the right command.

### Step 1: Open the project folder in Terminal

The **project folder** is the folder that contains this README (the file you’re reading). For example, it might be named `csv-scrubber`.

1. Open **Terminal**.
2. Type `cd ` (with a space after `cd`).
3. Drag the **project folder** from Finder into the Terminal window. The path will appear automatically.
4. Press **Return**.

You’re now “in” the project folder. Keep this Terminal window open for the next steps.

### Step 2: Create your .env file

In the same Terminal window, type this and press **Return**:

```bash
cp .env.example .env
```

This creates a file named `.env` that the toolkit uses for your API keys. You’ll edit it in the next step.

### Step 3: Install the toolkit’s dependencies

In the same Terminal window, type:

```bash
pip3 install -r requirements.txt
```

Wait until it finishes. If you see “command not found,” try:

```bash
pip install -r requirements.txt
```

### Step 4: Add your API key (only for phone verification)

If you plan to **verify phone numbers** (keep only cell phones), you need a LandlineRemover API key.

1. Open the project folder in **Finder**.
2. Open the file named **`.env`** in TextEdit (or any text editor). If you don’t see `.env`, press **Cmd + Shift + .** to show hidden files.
3. Find the line that says `LANDLINEREMOVER_API_KEY=`.
4. After the `=`, paste your API key (no spaces). Save and close the file.

If you only want to **clean lists by keywords**, you can skip this step.

---

## Where to put your CSV files

- Put **all your CSV files** in the **project folder** (the same folder as this README).
- Always run the commands below **from that folder** in Terminal (using the same `cd` trick: `cd ` then drag the folder).

---

## Run your first clean

**Cleaning** means: keep rows that match certain words, remove the rest.

1. Open the project folder and go into the **execution** folder. Open **clean_list_template.py** in TextEdit (or any text editor).
2. Find the line that says `INPUT_FILE = ...`. Change it to your CSV filename in quotes, e.g. `INPUT_FILE = "My_List.csv"`.
3. Find `INCLUDE_KEYWORDS`. Add the words you **want to keep** (e.g. `"solar"`, `"roof"`).
4. Find `EXCLUDE_KEYWORDS`. Add the words that mean **remove this row** (e.g. `"electrician"`).
5. Save the file.
6. In Terminal (with the project folder as the current folder), run:

```bash
python3 execution/clean_list_template.py
```

7. When it finishes, you’ll see two new files in the project folder:
   - **cleaned_list.csv** — rows that were kept
   - **removed_rows.csv** — rows that were removed (with the reason for each)

---

## What each script does

| What you want to do | Command to run |
|---------------------|----------------|
| Clean any list by keywords | `python3 execution/clean_list_template.py` (edit the script first: set your file name and keywords) |
| Clean a solar/roofing list | `python3 execution/clean_solar_list.py` (edit the script to set your CSV filename) |
| Clean a pest control list | `python3 execution/clean_pest_control_list.py` (edit the script to set your CSV filename) |
| See what columns your CSV has | `python3 execution/inspect_csv.py "YourFile.csv"` (replace YourFile.csv with your file name) |
| Keep only cell phone numbers | `python3 execution/verify_phone_numbers.py cleaned_list.csv` (you need the API key in `.env`) |
| Preview which rows were removed | `python3 execution/audit_removed.py` or `python3 execution/audit_removed.py removed_pest_control_rows.csv` |
| Split a huge CSV into smaller files | Use the script in `linkedin_jobs_data/split_csv.py` (edit it to set your file name) |
| Enrich list with personalized outreach | `python3 execution/enrich_list.py` (edit the script for paths; you need Firecrawl key in `.env`) |

**Remember:** Always run these from the project folder in Terminal (e.g. `cd ` then drag the project folder).

---

## If something goes wrong

- **“File not found” or “Input file not found”**  
  You’re probably not in the project folder. In Terminal, type `cd ` and drag the project folder again, then run the command. Also check that the filename in the script exactly matches your CSV file name.

- **“Set LANDLINEREMOVER_API_KEY in .env”**  
  Open the `.env` file in the project folder. Make sure there is a line like `LANDLINEREMOVER_API_KEY=your_key_here` with your real key after the `=`. No spaces. Save the file.

- **“No module named ‘dotenv’” or “No module named ‘requests’”**  
  Run `pip3 install -r requirements.txt` again from the project folder in Terminal.

- **API error or “Invalid key”**  
  Check that the key in `.env` is correct and that there are no extra spaces or quotes around it.

---

## Large files (5GB+)

The toolkit is built so you can use very large CSV files without your Mac running out of memory.

- **Cleaning** (template, solar, pest) already processes **one row at a time**, so even 5GB+ files are fine.
- **Phone verification** processes in **chunks** (10,000 rows at a time by default). If your Mac is low on memory, you can add `CHUNK_SIZE=5000` to your `.env` file to use smaller chunks.

For huge files, you can also split the CSV into smaller files first (using the split script), then run clean or verify on each part.

---

## Optional: Run with Docker (Mac)

If you have [Docker for Mac](https://docs.docker.com/desktop/install/mac-install/) installed, you can run the toolkit inside Docker so you don’t need to install Python on your Mac.

1. Open Terminal and go to the project folder (`cd ` then drag the folder).
2. Build the image once:

```bash
docker build -t csv-scrubber .
```

3. Run a script (example: clean list):

```bash
docker run --rm -v "$(pwd):/app" -w /app csv-scrubber python3 execution/clean_list_template.py
```

You can change the last part to run a different script (e.g. `execution/verify_phone_numbers.py cleaned_list.csv`). Your `.env` and CSV files in the project folder are available to the container.
