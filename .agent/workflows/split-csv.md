---
description: How to split large CSV files into smaller parts
---

# CSV Splitting Workflow

## Steps

1. Count the actual data rows in the CSV (using Python's csv module to handle multi-line entries correctly)
2. Split the CSV into files with 500 entries each
3. Preserve the header row in each output file

## File Naming Convention

**IMPORTANT:** Always use the original filename + part number for naming split files.

Format: `[Original Filename] part X.csv`

Examples:
- `Customer Data.csv` → `Customer Data part 1.csv`, `Customer Data part 2.csv`, etc.
- `Linkedin jobs- appointment setter.csv` → `Linkedin jobs- appointment setter part 1.csv`, `Linkedin jobs- appointment setter part 2.csv`, etc.

## Output Location

Place split files in a `split_files/` subdirectory within the same folder as the original CSV.
