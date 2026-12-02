import os
import time
import requests
from datetime import datetime

LOCAL_AUTHORITY_ID = 508          # City of London — changable to any authority
BASE_URL = "https://ratings.food.gov.uk/api/open-data-files/FHRS{id}en-GB.xml"
TIMEOUT = 90
MAX_RETRIES = 3

def fetch_xml():
    url = BASE_URL.format(id=LOCAL_AUTHORITY_ID)
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.get(url, timeout=TIMEOUT)
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as e:
            print(f"Attempt {attempt}/{MAX_RETRIES} failed: {e}")
            if attempt == MAX_RETRIES:
                raise
            time.sleep(5)

def save_raw(xml_text):
    os.makedirs("data/raw", exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    filename = f"data/raw/fhrs_{LOCAL_AUTHORITY_ID}_{timestamp}.xml"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(xml_text)
    print(f"Saved {len(xml_text)} characters to {filename}")

if __name__ == "__main__":
    xml = fetch_xml()
    if xml and "<EstablishmentDetail>" in xml:
        save_raw(xml)
    else:
        print("Response did not look like FHRS XML — not saving.")