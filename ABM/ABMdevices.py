"""
ABMDevices.py

    Handles authentication and data retrieval from Apple Business Manager’s API.
    Responsible for fetching, paginating, and caching device data.
"""

import requests
import time

class ABMDevices():
    """
    A helper class for interacting with Apple Business Manager (ABM) device APIs.

    Responsibilities:
    - Authenticate to ABM using client credentials + JWT assertion.
    - Retrieve all device records via the /v1/orgDevices endpoint.
    - Handle pagination and API rate-limiting automatically.
    """

    def __init__(self,client_id,client_assertion):
        self.devices = {}
        self.client_id = client_id
        self.client_assertion = client_assertion
        self.access_token = self._get_access_token()

    def _get_access_token(self):
        url = "https://account.apple.com/auth/oauth2/token"
        headers = {
            "Host": "account.apple.com",  
            "Content-Type": "application/x-www-form-urlencoded"
        }
        params = {
            "grant_type": "client_credentials",
            "client_id": self.client_id,
            "client_assertion_type": "urn:ietf:params:oauth:client-assertion-type:jwt-bearer",
            "client_assertion": self.client_assertion,
            "scope": "business.api"
        }

        r = requests.post(url, params=params, headers=headers)
        if not r.ok:
            raise Exception(f"Error: {r.status_code} - {r.text}")
        
        return r.json()["access_token"]

    def get_device(self, serial_number):
        # Check cache first
        if serial_number in self.devices:
            print(f"{serial_number} found in devices — not going via API")
            return self.devices[serial_number]

        url = f"https://api-business.apple.com/v1/orgDevices/{serial_number}"
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }

        print(f"Fetching URL: {url}")

        for attempt in range(5):  # retry logic
            try:
                response = requests.get(url, headers=headers, timeout=(5, 30))

                # Handle Apple ABM rate limiting (HTTP 429)
                if response.status_code == 429:
                    retry_after = response.headers.get("Retry-After")
                    delay = int(retry_after) if retry_after else 5
                    print(f"Warning: Rate limited — waiting {delay}s before retrying...")
                    time.sleep(delay)
                    continue

                # Handle "not found" case
                if response.status_code == 404:
                    print(f"Warning: Device {serial_number} not found in ABM.")
                    return None

                # Raise exception for other 4xx/5xx
                response.raise_for_status()

                # Parse JSON safely
                json_data = response.json()
                if "data" not in json_data:
                    print(f"Error: Unexpected JSON structure — missing 'data' key for {serial_number}")
                    return None

                data = json_data["data"]
                self.devices[data["id"]] = data
                return data  # Success, return device record

            except requests.exceptions.Timeout:
                print(f"Notice: Timeout on attempt {attempt + 1}, retrying in 5s...")
                time.sleep(5)

            except requests.exceptions.RequestException as e:
                print(f"Error: Request failed at attempt {attempt + 1}: {e}")
                time.sleep(5)

        # If all attempts failed
        print(f"Error: Could not fetch {serial_number} after multiple attempts.")
        return None

    def get_all_devices(self):
        """
        Fetch all devices from ABM using the paginated /orgDevices endpoint.

        - Automatically follows pagination using the 'next' link from response.
        - Handles API rate limiting (HTTP 429) with exponential backoff logic.
        - Aggregates all results into `self.devices`.

        Returns:
            dict: Dictionary of all device objects keyed by their ABM device ID.
        """
        page = 1
        url="https://api-business.apple.com/v1/orgDevices"
        headers = {
            "Authorization": f"Bearer {self.access_token }",
            "Content-Type": "application/json"
        }

        # Continue looping while Apple provides a "next" link
        while url:
            print(f"Fetching page {page}: {url}")
            for attempt in range(5): # This is the retry logic will retry up to 5 times
                try:
                    response = requests.get(url, headers=headers, timeout=(5, 30))
                    if response.status_code == 429:    # 429 is the error code to retry for rate limiting
                        retry_after = response.headers.get("Retry-After")
                        delay = int(retry_after) if retry_after else 5
                        print(f"Warning: Rate limited — waiting {delay}s before retrying...")
                        time.sleep(delay)
                        continue
                    response.raise_for_status()
                    break   #Break for loop if we did not need to retry
                except requests.exceptions.Timeout:
                    print(f"NOTICE: Timeout on attempt {attempt + 1}, retrying in 5s...")
                    time.sleep(5)
                except requests.exceptions.RequestException as e:
                    print(f"ERROR: Request failed at attempt {attempt + 1}, retrying in 5s..:  {e}")
                    time.sleep(5)

            
            # Merge the batch of device records into our main dictionary
            # Using device 'id' as the key to prevent duplicates
            data = response.json()
            batch = data.get("data", [])
            self.devices.update({d["id"]: d for d in batch})


            print(f"Got {len(batch)} devices: {len(self.devices)} total")

            # Get the "next" link if it exists this is how we do paginated requests
            links = data.get("links", {})
            url = links.get("next")  # Will be None when there are no more pages
            page += 1
            
        return self.devices
