import requests
from JamfAuth import JamfAuth

class JamfComputers:
    def __init__(self,jamf_auth: "JamfAuth"):
        self.jamf_auth = jamf_auth
        self.computers = {}

    def get_computer_inventory_detail(self,computer_id):
        url = f"{self.jamf_auth.base_url}/api/v2/computers-inventory-detail/{computer_id}"
        headers = {
            "Authorization": f"Bearer {self.jamf_auth.get_access_token()}",
            "Accept": "application/json"
        }

        response = requests.get(url, headers=headers)
        response.raise_for_status()
        self.computers[response.json()["id"]] = response.json()
        return response.json()

    def patch_computer_inventory_detail(self, computer_id, update_fields):
        url = f"{self.jamf_auth.base_url}/api/v2/computers-inventory-detail/{computer_id}"
        headers = {
            "Authorization": f"Bearer {self.jamf_auth.get_access_token()}",
            "Accept": "application/json"
        }
        response = requests.patch(url, headers=headers, json=update_fields)
        response.raise_for_status()
        print(f"Patch result: {response.status_code}")
    
    def get_all_computers(self):
        page = 0
        page_size = 100  # max allowed is usually 200
        headers = {
            "Authorization": f"Bearer {self.jamf_auth.get_access_token()}",
            "Accept": "application/json"
        }
        
        sections = [
            "GENERAL", "DISK_ENCRYPTION", "PURCHASING", "APPLICATIONS", "STORAGE",
            "USER_AND_LOCATION", "CONFIGURATION_PROFILES", "PRINTERS", "SERVICES",
            "HARDWARE", "LOCAL_USER_ACCOUNTS", "CERTIFICATES", "ATTACHMENTS",
            "PACKAGE_RECEIPTS", "SECURITY", "OPERATING_SYSTEM", "LICENSED_SOFTWARE",
            "IBEACONS", "SOFTWARE_UPDATES", "EXTENSION_ATTRIBUTES", "CONTENT_CACHING",
            "GROUP_MEMBERSHIPS"
        ]

        section_params = "&".join(f"section={s}" for s in sections)

        while True:
            url = (
                    f"{self.jamf_auth.base_url}/api/v2/computers-inventory?"
                    f"{section_params}&page={page}&page-size={page_size}"
            )
            
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            data = response.json()

            devices = data["results"]
            self.computers.update({device["id"]: device for device in devices})

            # Stop when there are no more pages
            if not data.get("results") or len(devices) < page_size:
                break
            page += 1