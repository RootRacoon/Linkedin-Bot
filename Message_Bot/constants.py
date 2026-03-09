"""This module contains constants to be used in the main file."""

import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)

# Load configurable personal info from my_data.json
_data_path = os.path.join(ROOT_DIR, "my_data.json")
if os.path.exists(_data_path):
    with open(_data_path) as _f:
        _data = json.load(_f)
    _MESSAGE_TEXT = _data.get("Message Template", "")
    _MY_NAME = _data.get("Name", "")
    _RESUME_PATH = _data.get("Resume Path", "")
else:
    _MESSAGE_TEXT = ""
    _MY_NAME = ""
    _RESUME_PATH = ""


class Constant:
    """Constant class has variables."""

    PICKLE_FILE = os.path.join(BASE_DIR, "info.pickle")
    LOG_FMT = "%(asctime)s %(levelname)s %(thread)d - %(message)s"
    LOGIN_LINKEDIN = "https://www.linkedin.com/login"
    FIND_USERNAME = "username"
    FIND_PASSWORD = "password"
    CONNECTION_URL = "https://www.linkedin.com/search/results/people/"
    FIND_SEARCH_BOX = "search-global-typeahead__input"
    LOCATION_BUTTON = "searchFilter_geoUrn"
    FIND_DETAILS = "job-details"
    LINKEDIN_URL = "https://www.linkedin.com/"
    CSV_HEADER = ["Job Role", "Company Name", "Job Location", "More Info", "Job ID"]
    FIND_JOBS = "occludable-update"
    MESSAGE_TEXT = _MESSAGE_TEXT
    MY_NAME = _MY_NAME
    RESUME_PATH = _RESUME_PATH
