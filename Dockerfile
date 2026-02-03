# CSV Scrubbing Toolkit — production-style run
# Build: docker build -t csv-scrubber .
# Run (mount project folder so .env and CSVs are available):
#   docker run --rm -v "$(pwd):/app" -w /app csv-scrubber python3 execution/inspect_csv.py "YourFile.csv"

FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY execution/ execution/
COPY directives/ directives/
COPY linkedin_jobs_data/ linkedin_jobs_data/

# Default: show help if no command is given
CMD ["python3", "execution/inspect_csv.py"]
