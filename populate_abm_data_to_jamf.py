import os, sys
from constants import *
from dotenv import load_dotenv
from ABM.ABMdevices import ABMDevices
from Jamf.JamfAuth import JamfAuth
from Jamf.JamfComputers import JamfComputers
from Jamf.JamfComputerGroup import JamfComputerGroup
from datetime import datetime
import logging

# ------------------------------------------------------------------------------------------------
# Logging Configuration
# ------------------------------------------------------------------------------------------------
LOG_FILE = "abm_to_jamf.log"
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
def process_computers(abm_devices, jamf_computers):
    """
    Update the computers with ABM Data
    """
    for computer in jamf_computers.computers.values():
        serial_number = computer['hardware']['serialNumber']
        id = computer["id"]

        # Skip if the device is not in ABM
        abm_device = abm_devices.get_device(serial_number)
        if not abm_device:
            logging.info(f"Skipping {serial_number}: not found in ABM")
            continue

        order_date = abm_devices.devices[serial_number]["attributes"]["orderDateTime"]
        order_number = abm_devices.devices[serial_number]["attributes"]["orderNumber"]
        purchase_source_id = abm_devices.devices[serial_number]["attributes"]["purchaseSourceId"]
        
        # Convert Date format to Jamf Compatible
        order_date = datetime.fromisoformat(order_date.replace("Z", "+00:00"))
        order_date = order_date.strftime("%Y-%m-%d")

        # Map purchase source id to a human readable vendor
        if purchase_source_id in VENDORS.keys():
            purchase_source_id = VENDORS[purchase_source_id]

        patch_data = {
            "purchasing": {
                "purchased": True,
                "poNumber": order_number,
                "vendor": purchase_source_id,
                "poDate": order_date,
            }
        }

        # Update Purchasing Information
        jamf_computers.patch_computer_inventory_detail(id,patch_data)

# ---------------------------------------------------------------------
# Main Entry Point
# ---------------------------------------------------------------------
def main():
    env = load_env_vars()
    abm_client_assertion = load_client_assertion()

    jamf_auth = JamfAuth(
        env["JAMF_BASE_URL"],
        env["JAMF_CLIENT_ID"],
        env["JAMF_CLIENT_SECRET"]
    )
    # Get the members of the desired smart group
    jamf_computer_group = JamfComputerGroup(jamf_auth)
    jamf_computer_group.get_smart_computer_group_membership(GROUP_TO_UPDATE)

    # Grab computer details for the group members
    jamf_computers = JamfComputers(jamf_auth)
    for member in jamf_computer_group.members:
        jamf_computers.get_computer_inventory_detail(member)

    abm_devices = ABMDevices(env["ABM_CLIENT_ID"], abm_client_assertion)
    process_computers(abm_devices, jamf_computers)


if __name__ == "__main__":
    main()