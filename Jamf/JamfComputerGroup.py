import requests
from JamfAuth import JamfAuth

class JamfComputerGroup:
    def __init__(self, jamf_auth: "JamfAuth"):
        self.jamf_auth = jamf_auth
        self.members = {}

    def get_smart_computer_group_membership(self, group_id):
        url = f"{self.jamf_auth.base_url}/api/v2/computer-groups/smart-group-membership/{group_id}"
        headers = {
            "Authorization": f"Bearer {self.jamf_auth.get_access_token()}",
            "Accept": "application/json"
        }

        response = requests.get(url, headers=headers)
        response.raise_for_status()
        self.members = response.json().get("members", [])
        return self.members