"""This Bot is intended to send messages to connections with job referral requests."""

import json
import logging
import os
import pickle
import re
import time
import traceback

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from constants import Constant

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)


class LinkedInJobBot(Constant):
    """The bot class has methods which will navigate through the website and send messages."""

    def __init__(self, username: str, password: str, job_title: str, required_keyword: str, path: str):
        """Initialize the bot.

        Args:
            username (str): Username in linkedin account(Email)
            password (str): Password of linkedin account
            job_title (str): The role you want to look for. (Eg. Software Engineer)
            required_keyword (str): Keyword to filter results.
            path (str): The path where your chrome driver is.
        """
        super().__init__()
        logging.basicConfig(
            filename=os.path.join(BASE_DIR, "log.log"), format=self.LOG_FMT, level=logging.INFO)
        logging.info("Object instantiated")
        os.environ["PATH"] += r'{}'.format(path)
        options = webdriver.ChromeOptions()
        options.add_experimental_option('excludeSwitches', ['enable-logging'])
        self.driver = webdriver.Chrome(path, options=options)
        self.driver.maximize_window()
        self.username = username
        self.password = password
        self.job_title = job_title
        self.required_keyword = required_keyword

    def login_to_linkedin(self):
        """Login to the linkedin website."""
        logging.info("Logging to LinkedIn")
        self.driver.get(self.LOGIN_LINKEDIN)
        user = self.driver.find_element(By.ID, self.FIND_USERNAME)
        user.send_keys(self.username)
        pass_ = self.driver.find_element(By.ID, self.FIND_PASSWORD)
        pass_.send_keys(self.password)
        time.sleep(1)
        pass_.send_keys(Keys.RETURN)

    def save_cookies(self):
        """Cookies saved so that login does not occur every time."""
        with open(self.PICKLE_FILE, 'wb') as f:
            pickle.dump(self.driver.get_cookies(), f)
            logging.info("Cookies saved to Local")

    def fetch_cookies(self):
        """Fetch the saved cookies."""
        with open(self.PICKLE_FILE, 'rb') as f:
            cookies = pickle.load(f)
            for cookie in cookies:
                self.driver.add_cookie(cookie)
            logging.info("Cookies fetched by browser")

    def scroll_to(self, element):
        """Scroll to the particular element."""
        try:
            self.driver.execute_script("arguments[0].scrollIntoView();", element)
        except Exception as e:
            traceback.print_exc()
            print(e)

    def send_message(self, connections_data):
        """Send messages to connections found in connection_data."""
        logging.info("Open Connections Page")
        self.driver.get('https://www.linkedin.com/mynetwork/invite-connect/connections/')
        self.driver.implicitly_wait(5)

        connection_list_xpath = "//main[@class='scaffold-layout__main']//div[contains(@class, 'scaffold-finite-scroll')]//div[@class='scaffold-finite-scroll__content']/ul/li"
        connection_list = self.driver.find_elements(By.XPATH, connection_list_xpath)

        for i in range(1, len(connection_list)):
            connection_single_profile_href_xpath = f"//main[@class='scaffold-layout__main']//div[contains(@class, 'scaffold-finite-scroll')]//div[@class='scaffold-finite-scroll__content']/ul/li[{i}]//a"
            connection_single_profile_href = self.driver.find_elements(By.XPATH, connection_single_profile_href_xpath)
            self.scroll_to(connection_single_profile_href[0])
            profile_link = connection_single_profile_href[0].get_attribute('href')
            profile_link = re.sub(r'\/$', '', profile_link)

            for company_name in connections_data.keys():
                for location in connections_data[company_name].keys():
                    job_ids = connections_data[company_name][location]['job_ids']
                    profile_links = connections_data[company_name][location]['profile_links']

                    if profile_link in profile_links.keys():

                        self.driver.execute_script("window.open('');")
                        self.driver.switch_to.window(self.driver.window_handles[1])
                        self.driver.get(profile_link)

                        time.sleep(2)

                        try:
                            close_message_box_xpath = "//button[contains(@class,'msg-form__send-button')]//li-icon[@type='close']"
                            close_message_box = self.driver.find_elements(By.XPATH, close_message_box_xpath)
                            close_message_box[0].click()
                        except:
                            traceback.print_exc()

                        try:
                            name_xpath = "//div[contains(@class, 'pv-text-details__left-panel')]/div[1]/span/a/h1"
                            name = self.driver.find_elements(By.XPATH, name_xpath)
                            full_name = name[0].get_attribute('innerHTML')
                            first_name = re.sub(r'\s[^\s]*$', '', full_name)

                            message_button_xpath = "//div[contains(@class, 'pvs-profile-actions')]//div[contains(@class, 'profile-action-compose-option')]//span[text()='Message']"
                            message_button = self.driver.find_elements(By.XPATH, message_button_xpath)
                            message_button[0].click()

                            lowest_count = {}

                            for job in job_ids.keys():

                                applied_count = connections_data[company_name][location]['job_ids'][job]

                                if applied_count is None:
                                    applied_count = 0

                                if applied_count < 4:

                                    if lowest_count:
                                        key = list(lowest_count.keys())[0]
                                        count = lowest_count[key]

                                        if applied_count < count:
                                            lowest_count = {}
                                            lowest_count[job] = applied_count

                                    else:
                                        lowest_count[job] = applied_count

                                    job_id = list(lowest_count.keys())[0]

                                    job_url = 'https://www.linkedin.com/jobs/view/' + str(job_id)

                                    FULL_MESSAGE_TEXT = 'Hey ' + first_name + ',\n\n' + self.MESSAGE_TEXT + job_url + '\n\nRegards,\n\n' + self.MY_NAME

                                    message_box_xpath = "//div[contains(@class, 'msg-form__contenteditable')] [@aria-label='Write a message…']/p"
                                    message_box = self.driver.find_elements(By.XPATH, message_box_xpath)
                                    message_box[0].send_keys(FULL_MESSAGE_TEXT)

                                    attatch_button_xpath = "//div[contains(@class, 'msg-form__upload-attachment')]//input[@type='file']"
                                    attatch_button = self.driver.find_elements(By.XPATH, attatch_button_xpath)
                                    attatch_button[0].send_keys(self.RESUME_PATH)

                                    time.sleep(1)

                                    send_message_button_xpath = "//button[contains(@class,'msg-form__send-button')] [text()='Send']"
                                    send_message_button = self.driver.find_elements(By.XPATH, send_message_button_xpath)

                                    time.sleep(2)

                                    send_message_button[0].click()

                                    del connections_data[company_name][location]['profile_links'][profile_link]

                                    applied_count = connections_data[company_name][location]['job_ids'][job_id]

                                    if applied_count is not None:
                                        connections_data[company_name][location]['job_ids'][job_id] = applied_count + 1
                                    else:
                                        connections_data[company_name][location]['job_ids'][job_id] = 1

                                    connection_data_path = os.path.join(ROOT_DIR, "Connections_Bot", "connection_data.json")
                                    with open(connection_data_path, "w") as outfile:
                                        json.dump(connections_data, outfile, indent=4)

                        except:
                            traceback.print_exc()

                        self.driver.close()
                        self.driver.switch_to.window(self.driver.window_handles[0])

    def close_browser(self):
        """Close browser after execution."""
        logging.info("Closing browser")
        self.driver.close()
        self.driver.quit()

    def MainFunc(self):
        """Load connection data and send messages."""
        try:
            time.sleep(1)
            connection_data_path = os.path.join(ROOT_DIR, "Connections_Bot", "connection_data.json")
            connections_data_file = open(connection_data_path, "r")
            connections_data = json.load(connections_data_file)
            connections_data_file.close()

            if len(connections_data.keys()) == 0:
                print("Json Empty")
                quit()

            self.send_message(connections_data)

        except Exception as e:
            print(e)
            traceback.print_exc()
            return -1

    def start_linkedin_bot(self):
        """Start the linkedin bot."""
        if (os.path.exists(self.PICKLE_FILE)):
            logging.info("Cookies exist. No need to Login")
            self.driver.get(self.LINKEDIN_URL)
            self.fetch_cookies()
            self.driver.get(self.LINKEDIN_URL)
        else:
            logging.info("Cookies do not exist. Creating...")
            self.login_to_linkedin()
            self.save_cookies()

        self.MainFunc()


if __name__ == "__main__":

    with open(os.path.join(ROOT_DIR, "my_data.json")) as f:
        data = json.load(f)
    email = data["Email"]
    password = data["Password"]
    job_title = data["Job Title"]
    required_keyword = data["Required Keyword"]
    path = data["Driver Path"]

    bot = LinkedInJobBot(email, password, job_title, required_keyword, path)
    bot.start_linkedin_bot()
