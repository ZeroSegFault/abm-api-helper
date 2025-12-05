## This code is taken from the Apple Developer API documentation for ABM and modified slighty for our project
## https://developer.apple.com/documentation/apple-school-and-business-manager-api
## https://developer.apple.com/documentation/apple-school-and-business-manager-api/implementing-oauth-for-the-apple-school-and-business-manager-api

import os
import datetime as dt
import uuid as uuid
from authlib.jose import jwt
from Crypto.PublicKey import ECC
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

team_id          = os.environ.get("ABM_TEAM_ID")       
client_id        = os.environ.get("ABM_CLIENT_ID")     
key_id           = os.environ.get("ABM_KEY_ID")       
private_key_file = os.environ.get("PRIVATE_KEY_FILE")
audience = "https://account.apple.com/auth/oauth2/v2/token"
alg = "ES256"


# Define the issue timestamp.
issued_at_timestamp = int(dt.datetime.now(dt.timezone.utc).timestamp())
# Define the expiration timestamp, which may not exceed 180 days from the issue timestamp.
expiration_timestamp = issued_at_timestamp + 86400*180 #180 Days


# Define the JWT headers.
headers = dict()
headers['alg'] = alg
headers['kid'] = key_id

# Define the JWT payload.
payload = dict()
payload['sub'] = client_id
payload['aud'] = audience
payload['iat'] = issued_at_timestamp
payload['exp'] = expiration_timestamp
payload['jti'] = str(uuid.uuid4())
payload['iss'] = team_id

# Open the private key.
with open(private_key_file, 'rt') as file:
    private_key = ECC.import_key(file.read())

# Encode the JWT and sign it with the private key.
client_assertion = jwt.encode(
    header=headers,
    payload=payload,
    key=private_key.export_key(format='PEM')
).decode('UTF-8')

# Save the client assertion to a file.
with open('client_assertion.txt', 'w') as output:
     output.write(client_assertion)