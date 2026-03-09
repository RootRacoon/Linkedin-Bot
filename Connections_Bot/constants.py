"""This module contains constants to be used in the main file."""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)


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
