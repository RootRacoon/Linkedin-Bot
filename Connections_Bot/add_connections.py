"""This Bot is intended to find connections at companies from job search results and send connect requests."""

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
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)


class LinkedInJobBot(Constant):
    """The bot class has methods which will navigate through the website and search jobs based on keywords."""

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
        """Scroll to the particular job item."""
        try:
            self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
        except Exception as e:
            traceback.print_exc()
            print(e)

    def search_for_connections(self, job_role, company_name, job_location, job_id, connections_data):
        """Search for connections at a company."""
        logging.info("Connection search with role and location and company")
        self.driver.get(self.CONNECTION_URL)
        self.driver.implicitly_wait(5)
        search_box = self.driver.find_elements(By.CLASS_NAME, self.FIND_SEARCH_BOX)
        try:
            search_box[0].send_keys(self.job_title)
            time.sleep(2)
            search_box[0].send_keys(Keys.ENTER)
            time.sleep(1)
            location_button = self.driver.find_elements(By.ID, self.LOCATION_BUTTON)
            location_button[0].click()

            location_input_xpath = "//div[@class='search-basic-typeahead search-vertical-typeahead']//input[@placeholder='Add a location']"
            location_input = self.driver.find_elements(By.XPATH, location_input_xpath)
            location_input[0].send_keys(job_location)
            time.sleep(2)

            loc_suggestion_box_parent_id = location_input[0].get_attribute('aria-owns')
            location_search_suggestion_box_xpath = "//div[@id='" + loc_suggestion_box_parent_id + "']/div/div/div[1]/span/span"
            location_search_suggestion_box = self.driver.find_elements(By.XPATH, location_search_suggestion_box_xpath)
            location_search_suggestion_box[0].click()

            location_search_button_xpath = "//div[@data-basic-filter-parameter-name='geoUrn']/div/div/div/div/form/fieldset//div[contains(@class, 'reusable-search-filters-buttons')]/button[2]"
            location_search_button = self.driver.find_elements(By.XPATH, location_search_button_xpath)
            location_search_button[0].click()

            company_button_id = 'searchFilter_currentCompany'
            company_button = self.driver.find_elements(By.ID, company_button_id)
            company_button[0].click()

            company_input_xpath = "//div[@class='search-basic-typeahead search-vertical-typeahead']//input[@placeholder='Add a company']"
            company_input = self.driver.find_elements(By.XPATH, company_input_xpath)
            company_input[0].send_keys(company_name)
            time.sleep(2)

            company_suggestion_box_parent_id = company_input[0].get_attribute('aria-owns')
            company_search_suggestion_box_xpath = "//div[@id='" + company_suggestion_box_parent_id + "']/div/div/div[1]/span/span"
            company_search_suggestion_box = self.driver.find_elements(By.XPATH, company_search_suggestion_box_xpath)
            company_search_suggestion_box[0].click()

            time.sleep(1)
            company_search_button_xpath = "//div[@data-basic-filter-parameter-name='currentCompany']/div/div/div/div/form/fieldset//div[contains(@class, 'reusable-search-filters-buttons')]/button[2]"
            company_search_button = self.driver.find_elements(By.XPATH, company_search_button_xpath)
            company_search_button[0].click()
            time.sleep(2)

            def Get_Data_From_Page(self, job_role, company_name, job_location, job_id, number_of_results, requests_sent_count):

                nonlocal connections_data

                for i in range(1, number_of_results):

                    if requests_sent_count > 5:
                        break

                    single_search_result_profile_link_xpath = "//ul[contains(@class, 'reusable-search__entity-result-list')]//li[@class='reusable-search__result-container'][{}]//a".format(i)
                    single_search_result_profile_link_element = self.driver.find_elements(By.XPATH, single_search_result_profile_link_xpath)

                    self.scroll_to(single_search_result_profile_link_element)

                    profile_link = single_search_result_profile_link_element[0].get_attribute('href')

                    self.driver.execute_script("window.open('');")
                    self.driver.switch_to.window(self.driver.window_handles[1])
                    self.driver.get(profile_link)

                    try:
                        direct_connect_button_xpath = "//div[contains(@class, 'pvs-profile-actions')]//button[contains(@aria-label, 'connect')]//span[text()='Connect']"
                        direct_connect_button = self.driver.find_elements(By.XPATH, direct_connect_button_xpath)

                        if len(direct_connect_button) > 0:
                            direct_connect_button[0].click()
                        else:
                            more_action_button_xpath = "//button[@aria-label='More actions']/span[text()='More']"
                            more_action_button = self.driver.find_elements(By.XPATH, more_action_button_xpath)
                            more_action_button[1].click()

                            connect_button_level_1_xpath = "//div[@class='artdeco-dropdown__content-inner']//span[text()='Connect']"
                            connect_button_level_1 = self.driver.find_elements(By.XPATH, connect_button_level_1_xpath)
                            if len(connect_button_level_1) > 0:
                                connect_button_level_1[1].click()

                        connect_send_button_xpath = "//button[@aria-label='Send now']/span[text()='Send']"
                        connect_send_button = self.driver.find_elements(By.XPATH, connect_send_button_xpath)

                        if len(connect_send_button) > 0:
                            connect_send_button[0].click()

                        conn_requests_success = True
                        requests_sent_count += 1

                    except:
                        traceback.print_exc()
                        conn_requests_success = False

                    if conn_requests_success:
                        profile_link = re.sub(r'\?mini[^\"]*$', '', profile_link)

                        if company_name in connections_data.keys():
                            if job_location in connections_data[company_name].keys():
                                if job_id not in connections_data[company_name][job_location]['job_ids']:
                                    connections_data[company_name]['job_ids'].append(int(job_id))
                                if profile_link not in connections_data[company_name][job_location]['profile_links']:
                                    connections_data[company_name][job_location]['profile_links'].append(profile_link)
                            else:
                                temp_dic = {}
                                temp_dic[job_location] = {'job_ids': [], 'profile_links': []}
                                temp_dic[job_location]['job_ids'].append(int(job_id))
                                temp_dic[job_location]['profile_links'].append(profile_link)
                                connections_data[company_name] = temp_dic
                        else:
                            temp_dic = {}
                            temp_dic[job_location] = {'job_ids': [], 'profile_links': []}
                            temp_dic[job_location]['job_ids'].append(int(job_id))
                            temp_dic[job_location]['profile_links'].append(profile_link)
                            connections_data[company_name] = temp_dic

                    self.driver.close()
                    self.driver.switch_to.window(self.driver.window_handles[0])

                return requests_sent_count

            pagination_xpath = "//ul[contains(@class, 'artdeco-pagination__pages')]"
            pagination_parent = self.driver.find_elements(By.XPATH, pagination_xpath)

            requests_sent_count = 0

            for i in range(1, 6):
                if requests_sent_count > 5:
                    break

                if i > 1:
                    try:
                        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                        pages_xpath = f'//button[@aria-label="Page {i}"]'
                        next_page = self.driver.find_element(By.XPATH, pages_xpath)
                        next_page.click()
                        time.sleep(1)
                    except:
                        break

                all_search_results_xpath = "//div[@class='search-results-container']//ul[contains(@class, 'reusable-search__entity-result-list')]//li[@class='reusable-search__result-container']"
                single_search_result_profile_link_element = self.driver.find_elements(By.XPATH, all_search_results_xpath)
                number_of_results = len(single_search_result_profile_link_element)
                time.sleep(5)
                if number_of_results > 0:
                    requests_sent_count = Get_Data_From_Page(self, job_role, company_name, job_location, job_id, number_of_results, requests_sent_count)

            connection_data_path = os.path.join(BASE_DIR, "connection_data.json")
            with open(connection_data_path, "w") as outfile:
                json.dump(connections_data, outfile)

        except Exception as e:
            print(e)
            traceback.print_exc()
            quit()

    def close_browser(self):
        """Close browser after execution."""
        logging.info("Closing browser")
        self.driver.close()
        self.driver.quit()

    def DataFromCSV(self):
        """Read job data from CSV and search for connections at each company."""
        today = datetime.now()
        combined_date = f"{today.year}_{today.month}_{today.day}"

        filename = f"job_details_{combined_date}.csv"
        outputs_dir = os.path.join(ROOT_DIR, "outputs")
        filepath = os.path.join(outputs_dir, filename)

        if not os.path.exists(filepath):
            print('No csv found, exiting')
            return -1

        try:
            time.sleep(1)
            df = pd.read_csv(filepath)

            for ind in df.index:

                connection_data_path = os.path.join(BASE_DIR, "connection_data.json")
                connections_data_file = open(connection_data_path, "r")
                connections_data = json.load(connections_data_file)
                connections_data_file.close()

                if len(connections_data.keys()) == 0:
                    connections_data = {}

                job_role = df['Job Role'][ind]
                company_name = df['Company Name'][ind]
                job_location = df['Job Location'][ind]
                job_id = df['Job ID'][ind]

                if r',' not in job_location:
                    job_location = re.sub(r'\s*\([^\(\)]*\)', '', job_location)
                else:
                    while r',' in job_location:
                        if re.search(r'\,[^\,]+$', job_location) is not None:
                            job_location = re.sub(r'\s*\([^\(\)]*\)', '', job_location)
                            last_part = re.search(r'\,[^\,]*$', job_location).group()
                            last_part = re.sub(r'\,\s*', '', last_part)
                            if len(last_part) <= 3:
                                last_part = re.search(r'\,[^\,]*$', job_location).group()
                                job_location = job_location.replace(last_part, '')
                            else:
                                job_location = last_part

                if company_name not in connections_data.keys():
                    self.search_for_connections(job_role, company_name, job_location, job_id, connections_data)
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

        self.DataFromCSV()


if __name__ == "__main__":

    from datetime import datetime

    with open(os.path.join(ROOT_DIR, "my_data.json")) as f:
        data = json.load(f)
    email = data["Email"]
    password = data["Password"]
    job_title = data["Job Title"]
    required_keyword = data["Required Keyword"]
    path = data["Driver Path"]

    bot = LinkedInJobBot(email, password, job_title, required_keyword, path)
    bot.start_linkedin_bot()
