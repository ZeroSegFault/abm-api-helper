import requests
from datetime import datetime, timedelta
class JamfAuth:
    def __init__(self,base_url,client_id,client_secret):
        self.base_url = base_url
        self.client_id = client_id
        self.client_secret = client_secret
        self.access_token = None
        self.token_expiry = None
        self._authenticate()
    
    def _authenticate(self):
        # Fetch and store a new access token.
        url = f"{self.base_url}/api/oauth/token"
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        data = {
            "grant_type": "client_credentials",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
        }

        response = requests.post(url, headers=headers, data=data)
        response.raise_for_status()

        token_data = response.json()
        self.access_token = token_data["access_token"]

        # Store expiry if available
        expires_in = token_data.get("expires_in", 1800)
        self.token_expiry = datetime.now() + timedelta(seconds=expires_in)

    def get_access_token(self):
        # Return a valid access token (refresh if expired).
        if not self.access_token or datetime.now() >= self.token_expiry:
            self._authenticate()
        return self.access_token