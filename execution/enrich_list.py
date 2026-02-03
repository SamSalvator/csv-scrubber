import csv
import json
import os
import sys
import time

from dotenv import load_dotenv

import requests

load_dotenv()

# Configuration
INPUT_FILE = "anti gravity workflows/execution/cleaned_solar_list.csv"
OUTPUT_FILE = "anti gravity workflows/execution/enriched_solar_list.csv"
Limit = None  # Set to None to process all

def get_personalized_message(name, description, website):
    api_key = os.environ.get("FIRECRAWL_API_KEY")
    if not api_key or not api_key.strip():
        raise ValueError("Set FIRECRAWL_API_KEY in .env (copy .env.example to .env and add your key).")
    url = "https://api.firecrawl.dev/v1/extract"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    # Prompt Template
    prompt = f"""
Role: System
Content: You are a direct response copywriter whose job is to write outreach messages using context from the website.

---

Role: Assistant
Content: You are a professional cold outreach writer.

Using the website context, please identify:
1. The industries that are the business's ideal clients and name 2–3 examples.
2. The primary service or product the business provides.
3. Use this information to complete the personalization factors in the script. You'll find them in "[ ]".

This is the website context – 
{{{{ $json.data.markdown }}}}

THis is company discription-

{description}

---

Role: User
Content: Here is the script –

 I found {name}  on Google. My name is Rich, I wanted to ask if I can work with you

I can bring you 10 people like [identify who the prospect’s ideal clients are and name 2–3 of their industries] who are looking for services like [identify what service the prospect provides] 

I am already working with a couple of people just like you so I can show you live results also.
Are you available anytime this week for a quick chat?

---

Role: Assistant
Content: Here is an example of a good output –

I found XLLR MEDIA on Google. My name is Rich, I wanted to ask if I can work with you

I can bring you 10 people like homeowners or local business owners who are looking for services like Residential solar installations or businesses looking for EV charging integration and microgrids

I am already working with a couple of people just like you so I can show you live results also.
Are you available anytime this week for a quick chat?

---

Role: Assistant
Content: Always follow the script.

---

Role: System
Content: Do not make the output word count longer than it is in the example given.

Do not start the output with anything besides how it is in the script.

Do not hallucinate or make up any information on your own.

---

Role: System
Content: IF YOU LACK CONTEXT TO WRITE THE MESSAGE, THIS IS YOUR FALLBACK MESSAGE –

I found {name} on Google. My name is Rich, I wanted to ask if I can work with you

I can bring you 5-7 people like homeowners or local business owners who are looking for services like Residential solar installations or businesses looking for EV charging integration and microgrids

I am already working with a couple of people just like you so I can show you live results also.
Are you available anytime this week for a quick chat?


---

Role: System
Content: If you do not find the business owner's name, then don't write anything in its place.

Just say "Hi, I found {name}  on Google" and continue with the script.

---

Role: User
Content: Don't write anything besides the final output. Nothing at all. Just the final message.


Formatting instruction:
Return ONLY a JSON object with a single "icebreaker" key
containing the personalized message.
    """
    
    payload = {
        "urls": [website],
        "prompt": prompt,
        "schema": {
            "type": "object",
            "properties": {
                "icebreaker": {"type": "string"}
            },
            "required": ["icebreaker"]
        }
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()
        if 'id' in data and 'data' not in data:
            job_id = data['id']
            print(f"Job queued (ID: {job_id}). Polling for results...")
            for _ in range(60): # 120s max
                time.sleep(2)
                check_url = f"https://api.firecrawl.dev/v1/extract/{job_id}"
                try:
                    resp = requests.get(check_url, headers=headers)
                    resp.raise_for_status()
                    status_data = resp.json()
                    
                    if status_data.get('status') == 'completed':
                        if 'data' in status_data:
                             return status_data['data'].get('icebreaker')
                        else:
                             print(f"Job completed but no data: {status_data}")
                             return None
                    elif status_data.get('status') == 'failed':
                        print(f"Job failed: {status_data}")
                        return None
                except Exception as e:
                    print(f"Polling error: {e}")
            
            print(f"Job timed out: {job_id}")
            return None
            
        if 'data' in data:
             return data['data'].get('icebreaker')
        else:
             print(f"DEBUG RESPONSE: {json.dumps(data, indent=2)}")
             return None
    except Exception as e:
        print(f"Error processing {website}: {e}")
        return None

def main():
    if not os.environ.get("FIRECRAWL_API_KEY") or not os.environ.get("FIRECRAWL_API_KEY").strip():
        print("Error: Set FIRECRAWL_API_KEY in .env (copy .env.example to .env and add your key).")
        sys.exit(1)
    if not os.path.exists(INPUT_FILE):
        print(f"Input file not found: {INPUT_FILE}")
        return

    # Check if we should resume
    start_index = 0
    mode = 'w'
    header_needed = True

    if os.path.exists(OUTPUT_FILE):
        try:
            with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                rows = list(reader)
                if len(rows) > 0:
                    # Subtract 1 for header
                    start_index = len(rows) - 1
                    if start_index < 0: start_index = 0
                    mode = 'a'
                    header_needed = False
                    print(f"Resuming from row {start_index} in output file (found {len(rows)} lines).")
        except Exception as e:
            print(f"Error reading existing output file: {e}. Starting fresh.")
            mode = 'w'
            header_needed = True

    with open(INPUT_FILE, 'r', encoding='utf-8') as infile, \
         open(OUTPUT_FILE, mode, newline='', encoding='utf-8') as outfile:
        
        reader = csv.DictReader(infile)
        fieldnames = reader.fieldnames + ['personalized']
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        
        if header_needed:
            writer.writeheader()

        count = 0
        processed_count = 0
        
        for row in reader:
            if count < start_index:
                count += 1
                continue

            if Limit and processed_count >= Limit:
                break
            
            name = row.get('name', '')
            website = row.get('website', '')
            description = row.get('description', '')
            
            print(f"Processing {count+1}: {name} ({website})")
            
            if website and website.strip():
                icebreaker = get_personalized_message(name, description, website)
                row['personalized'] = icebreaker if icebreaker else "FAILED_TO_GENERATE"
            else:
                row['personalized'] = "NO_WEBSITE"
            
            writer.writerow(row)
            outfile.flush() # Ensure data is written
            count += 1
            # Rate limit politeness
            time.sleep(1) 

    print(f"Finished processing {count} rows. Output saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
