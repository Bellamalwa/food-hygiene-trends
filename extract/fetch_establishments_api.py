import json
import os
import time
import requests
from datetime import datetime

HEADERS = {"x-api-version": "2", "Accept": "application/json"}
LOCAL_AUTHORITY_ID = 197
MAX_PAGES = 50
TIMEOUT = 60
MAX_RETRIES = 2

# Official open data file (example – replace with a real one from the open-data page if needed)
OPEN_DATA_URL = "https://ratings.food.gov.uk/OpenDataFiles/FHRS_en-GB.xml"  # or a JSON equivalent

def try_api():
    """Try to pull from the live API. Returns data or None if it fails."""
    url = "https://api.ratings.food.gov.uk/Establishments"
    all_establishments = []
    last_meta = {}
    page = 1

    try:
        while page <= MAX_PAGES:
            params = {
                "localAuthorityId": LOCAL_AUTHORITY_ID,
                "pageSize": 100,
                "pageNumber": page,
            }

            for attempt in range(1, MAX_RETRIES + 1):
                try:
                    response = requests.get(url, headers=HEADERS, params=params, timeout=TIMEOUT)
                    response.raise_for_status()
                    data = response.json()
                    break
                except requests.exceptions.RequestException as e:
                    print(f"API attempt {attempt} failed: {e}")
                    if attempt == MAX_RETRIES:
                        return None
                    time.sleep(3)

            establishments = data.get("establishments", [])
            if not establishments:
                break

            all_establishments.extend(establishments)
            last_meta = data.get("meta", {})
            print(f"API page {page}: {len(establishments)} establishments")

            if page >= last_meta.get("pageCount", 1):
                break
            page += 1

        if all_establishments:
            print(f"API success: {len(all_establishments)} establishments")
            return {"source": "api", "meta": last_meta, "establishments": all_establishments}
        return None

    except Exception as e:
        print(f"API failed completely: {e}")
        return None

def download_open_data():
    """Fallback: download the official open-data file."""
    print("Falling back to open-data file...")
    try:
        response = requests.get(OPEN_DATA_URL, timeout=60)
        response.raise_for_status()
        # For simplicity we save the raw content. You can parse XML later if needed.
        return {"source": "open_data", "raw_content": response.content}
    except Exception as e:
        print(f"Open data download also failed: {e}")
        return None

def save_raw(payload):
    os.makedirs("data/raw", exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    source = payload.get("source", "unknown")
    filename = f"data/raw/fhrs_{timestamp}_{source}.json"

    with open(filename, "w", encoding="utf-8") as f:
        if source == "api":
            json.dump(payload, f, indent=2, ensure_ascii=False)
        else:
            # For open data we just note that we saved the file
            json.dump({"source": "open_data", "note": "Raw file saved separately"}, f, indent=2)
            # Also save the raw file
            raw_filename = filename.replace(".json", ".xml")
            with open(raw_filename, "wb") as rf:
                rf.write(payload["raw_content"])
            print(f"Also saved raw file: {raw_filename}")

    print(f"Saved snapshot from {source} to {filename}")

if __name__ == "__main__":
    print("Trying API first...")
    payload = try_api()

    if not payload:
        payload = download_open_data()

    if payload:
        save_raw(payload)
    else:
        print("Both API and open-data failed. No snapshot saved.")