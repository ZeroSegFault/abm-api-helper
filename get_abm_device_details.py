import os, sys
from constants import *
from dotenv import load_dotenv
from ABM.ABMdevices import ABMDevices
from datetime import datetime
import logging
import json
import argparse


# ------------------------------------------------------------------------------------------------
# Logging Configuration
# ------------------------------------------------------------------------------------------------
LOG_FILE = "get_abm_device_details.log"
logging.basicConfig(
    level=logging.INFO,  # change to DEBUG for verbose output
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout)
    ]
)

# ------------------------------------------------------------------------------------------------
# Configuration and environment loading
# ------------------------------------------------------------------------------------------------
def load_env_vars():
    """
    Load environment variables from .env file
    """
    load_dotenv()
    required_vars = ["ABM_CLIENT_ID", "JAMF_BASE_URL", "JAMF_CLIENT_ID", "JAMF_CLIENT_SECRET"]
    env = {}
    
    for var in required_vars:
        value = os.getenv(var)
        if not value:
            logging.error(f"Missing environment variable: {var}")
            sys.exit(1)
        env[var] = value

    return env


def load_client_assertion(file_path="client_assertion.txt"):
    """
    Read and return the client_assertion file
    """
    try:
        with open(file_path, "r") as f:
            return f.read().strip()
    except Exception as e:
        logging.error(f"Failed to read client assertion file: {e}")
        sys.exit(1)

# ------------------------------------------------------------------------------------------------
# Device Processing
# ------------------------------------------------------------------------------------------------


def process_arguments() -> argparse.Namespace:
    """
    Process command line arguments
    """
    parser = argparse.ArgumentParser(description="Get ABM Device Details")
    parser.add_argument("--device-id", required=True, help="The device ID to fetch details for")
    return parser.parse_args()  


#----------------------------------------------------------------------
# Main Entry Point
# ---------------------------------------------------------------------
def main():
    arg = process_arguments()
    device_id = arg.device_id
    
    env = load_env_vars()
    abm_client_assertion = load_client_assertion()

    abm_devices = ABMDevices(env["ABM_CLIENT_ID"], abm_client_assertion)
    device_data = abm_devices.get_device(device_id)

    if device_data is None:
        logging.error(f"No data found for device ID: {device_id}")
        sys.exit(1)
        
    print(json.dumps(device_data, indent=2))



if __name__ == "__main__":
    main()