# scraper.py
# Downloads CSV files from EUROCONTROL Daily Traffic Variation dashboard

import os
import time
import logging
import re
import glob
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException, StaleElementReferenceException
import config

# Setup logging
logger = logging.getLogger(__name__)


class EUCTFDownloader:
    """Downloads CSV files from EUROCONTROL Daily Traffic Variation dashboard"""

    def __init__(self):
        self.driver = None
        self.download_dir = None
        self.logger = logger
        self.current_year_on_page = None

    def setup_driver(self):
        """Initialize Chrome driver with download preferences"""

        # Create download directory with timestamp
        self.download_dir = os.path.abspath(config.DOWNLOAD_DIR)
        os.makedirs(self.download_dir, exist_ok=True)

        chrome_options = Options()

        # Set download directory
        prefs = {
            "download.default_directory": self.download_dir,
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "plugins.always_open_pdf_externally": False,
            "safebrowsing.enabled": True
        }
        chrome_options.add_experimental_option("prefs", prefs)

        if config.HEADLESS_MODE:
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--disable-gpu')

        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--window-size=1920,1080')

        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.set_page_load_timeout(config.WAIT_TIMEOUT)

        self.logger.info(f"Chrome driver initialized")
        self.logger.info(f"Download directory: {self.download_dir}")

    def navigate_to_start_page(self):
        """Navigate to the starting page (2020)"""

        self.logger.info(f"Navigating to {config.START_URL}")

        self.driver.get(config.START_URL)
        time.sleep(config.PAGE_LOAD_DELAY)

        self.logger.info("Page loaded successfully")

    def wait_for_page_load(self):
        """Wait for dynamic content to load"""

        self.logger.info("Waiting for dynamic content to load...")

        try:
            # Wait for data table to appear
            wait = WebDriverWait(self.driver, config.WAIT_TIMEOUT)
            wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, config.SELECTORS['table_container']))
            )
            time.sleep(config.AJAX_WAIT_TIME)
            self.logger.info("Page content loaded")
            return True

        except TimeoutException:
            self.logger.warning("Timeout waiting for page content")
            return False

    def extract_year_from_page(self):
        """
        Extract the current year from page title.
        Title format: "Daily Traffic Variation - States (YYYY)"
        """

        try:
            # Find the h2 title
            title_elements = self.driver.find_elements(By.CSS_SELECTOR, config.SELECTORS['page_title'])

            for title in title_elements:
                text = title.text
                if 'Daily Traffic Variation - States' in text:
                    # Extract year using regex
                    match = re.search(r'\((\d{4})\)', text)
                    if match:
                        year = int(match.group(1))
                        self.logger.info(f"Detected year from page: {year}")
                        self.current_year_on_page = year
                        return year

            self.logger.warning("Could not extract year from page title")
            return None

        except Exception as e:
            self.logger.error(f"Error extracting year: {e}")
            return None

    def find_navigation_button(self, target_year):
        """
        Find the navigation button to reach target year.
        Returns button element or None.
        """

        try:
            # Look for button with text "Back to {year}"
            button_text = f"Back to {target_year}"

            # Find all buttons
            buttons = self.driver.find_elements(By.TAG_NAME, 'button')

            for button in buttons:
                if button_text in button.text:
                    self.logger.debug(f"Found button: {button.text}")
                    return button

            self.logger.warning(f"Navigation button for {target_year} not found")
            return None

        except Exception as e:
            self.logger.error(f"Error finding navigation button: {e}")
            return None

    def navigate_to_year(self, target_year):
        """
        Navigate to target year by clicking appropriate buttons.
        Returns True if successful.
        """

        self.logger.info(f"Navigating to year {target_year}...")

        # First, check current year
        current_year = self.extract_year_from_page()

        if current_year is None:
            self.logger.error("Could not determine current year on page")
            return False

        if current_year == target_year:
            self.logger.info(f"Already on year {target_year}")
            return True

        # Navigate step by step
        max_steps = abs(target_year - current_year) + 2  # Safety margin
        step = 0

        while current_year != target_year and step < max_steps:
            step += 1

            # Determine next year to navigate to
            if current_year < target_year:
                next_year = current_year + 1
            else:
                next_year = current_year - 1

            self.logger.info(f"Step {step}: Current year {current_year}, navigating to {next_year}")

            # Find and click navigation button
            button = self.find_navigation_button(next_year)

            if button is None:
                self.logger.error(f"Cannot find button to navigate to {next_year}")
                return False

            try:
                button.click()
                self.logger.info(f"Clicked: Back to {next_year}")

                # Wait for page to update
                time.sleep(config.AJAX_WAIT_TIME)
                self.wait_for_page_load()

                # Verify navigation succeeded
                current_year = self.extract_year_from_page()

                if current_year != next_year:
                    self.logger.warning(f"Navigation did not update page (expected {next_year}, got {current_year})")
                    # Try refreshing element detection
                    time.sleep(2)
                    current_year = self.extract_year_from_page()

            except Exception as e:
                self.logger.error(f"Error clicking navigation button: {e}")
                return False

        if current_year == target_year:
            self.logger.info(f"Successfully navigated to year {target_year}")
            return True
        else:
            self.logger.error(f"Failed to navigate to year {target_year} (stuck at {current_year})")
            return False

    def select_state(self, state_name):
        """
        Select a specific state from dropdown.
        Returns True if successful.
        """

        try:
            # Find state dropdown
            dropdown_element = self.driver.find_element(By.CSS_SELECTOR, config.SELECTORS['state_dropdown'])
            dropdown = Select(dropdown_element)

            # Select state by visible text
            dropdown.select_by_visible_text(state_name)
            self.logger.info(f"Selected state: {state_name}")

            # Wait for chart to update
            time.sleep(config.AJAX_WAIT_TIME)

            return True

        except NoSuchElementException:
            self.logger.warning("State dropdown not found")
            return False
        except Exception as e:
            self.logger.error(f"Error selecting state: {e}")
            return False

    def get_latest_download_file(self, pattern='*.xlsx', timeout=30):
        """
        Wait for and get the most recently downloaded file.
        Returns file path or None.
        """

        self.logger.info("Waiting for file download to complete...")

        start_time = time.time()
        latest_file = None

        while time.time() - start_time < timeout:
            # Find all files matching pattern in download directory
            files = glob.glob(os.path.join(self.download_dir, pattern))

            if files:
                # Get the most recent file
                latest_file = max(files, key=os.path.getctime)

                # Check if file is still being downloaded (.crdownload extension)
                if not latest_file.endswith('.crdownload') and not latest_file.endswith('.tmp'):
                    # File download complete
                    file_size = os.path.getsize(latest_file)
                    if file_size > 100:  # At least 100 bytes
                        self.logger.info(f"Download complete: {os.path.basename(latest_file)} ({file_size} bytes)")
                        return latest_file

            time.sleep(1)

        self.logger.error("Download timeout - file not found or incomplete")
        return None

    def download_file_for_current_year(self, state_name=None):
        """
        Download file (XLSX) for the currently displayed year.
        Returns file info dict or None.
        """

        # Use manually set year if available (for latest year case), otherwise extract from page
        year = self.current_year_on_page if self.current_year_on_page else self.extract_year_from_page()

        if year is None:
            self.logger.error("Could not determine current year for download")
            return None

        self.logger.info(f"Downloading file for year {year}" + (f", state {state_name}" if state_name else ""))

        # Select state if specified
        if state_name:
            if not self.select_state(state_name):
                self.logger.error(f"Failed to select state: {state_name}")
                return None

        try:
            # Find download button
            download_button = self.driver.find_element(By.CSS_SELECTOR, config.SELECTORS['download_button'])

            # Click download
            download_button.click()
            self.logger.info("Clicked Download button")

            # Wait for new file to appear
            time.sleep(2)

            # Get downloaded file
            downloaded_file = self.get_latest_download_file(
                pattern=config.DOWNLOAD_FILE_PATTERN,
                timeout=config.FILE_DOWNLOAD_TIMEOUT
            )

            if downloaded_file:
                # Rename file to include year and state
                ext = os.path.splitext(downloaded_file)[1]  # Get file extension (.xlsx, .csv, etc.)
                base_name = f"EUCTF_{year}"
                if state_name:
                    # Clean state name for filename
                    clean_state = state_name.replace(' ', '_').replace('/', '_')
                    base_name += f"_{clean_state}"

                base_name += ext
                new_path = os.path.join(self.download_dir, base_name)

                # Rename if not already named correctly
                if downloaded_file != new_path:
                    if os.path.exists(new_path):
                        os.remove(new_path)
                    os.rename(downloaded_file, new_path)
                    self.logger.info(f"Renamed to: {base_name}")
                    downloaded_file = new_path

                return {
                    'year': year,
                    'state': state_name,
                    'file_path': downloaded_file
                }

            else:
                self.logger.error("Download failed - file not found")
                return None

        except Exception as e:
            self.logger.error(f"Error during download: {e}")
            return None

    def determine_target_years(self):
        """
        Determine which years to extract based on configuration.
        Returns list of years.
        """

        if config.TARGET_YEARS is None:
            # Get latest year only
            # Navigate forward from 2020 until we can't find "Back to" button
            current_year = config.START_YEAR
            latest_year = current_year

            # Try to find the latest available year
            for year in range(config.START_YEAR, config.CURRENT_YEAR + 2):
                button = self.find_navigation_button(year + 1)
                if button:
                    latest_year = year + 1
                else:
                    break

            self.logger.info(f"Latest year detected: {latest_year}")
            return [latest_year]

        elif config.TARGET_YEARS == 'ALL':
            # Extract all years from START_YEAR to current
            years = list(range(config.START_YEAR, config.CURRENT_YEAR + 1))
            self.logger.info(f"Extracting all years: {years}")
            return years

        else:
            # Use specified years
            self.logger.info(f"Extracting specified years: {config.TARGET_YEARS}")
            return config.TARGET_YEARS

    def navigate_to_latest_year_and_download(self):
        """
        Navigate to the latest year by clicking forward buttons,
        then download the accumulated data.
        Returns downloaded file info or None.
        """

        self.logger.info("Navigating to latest year...")

        current_year = self.extract_year_from_page()
        if current_year is None:
            self.logger.error("Could not determine starting year")
            return None

        print(f"\nNavigating from {current_year} to latest year...")

        # Keep clicking forward until no more "Back to" buttons exist
        last_valid_year = current_year  # Track last year we successfully extracted

        while True:
            next_year = current_year + 1 if current_year else last_valid_year + 1
            button = self.find_navigation_button(next_year)

            if button is None:
                # No more forward buttons - we're at the latest year
                final_year = current_year if current_year else last_valid_year + 1
                self.logger.info(f"Reached latest year: {final_year}")
                print(f"  Reached latest year: {final_year}")
                break

            # Click button and navigate forward
            try:
                print(f"  Navigating to {next_year}...")
                button.click()
                self.logger.info(f"Clicked: Back to {next_year}")

                # Wait for AJAX and charts to load
                time.sleep(config.AJAX_WAIT_TIME)
                self.wait_for_page_load()

                # Additional wait for charts to render
                time.sleep(2)

                # Verify navigation succeeded
                new_year = self.extract_year_from_page()

                if new_year is None:
                    # Latest year doesn't have year in title - assume it's next_year
                    self.logger.info(f"Year not in title (latest year) - assuming {next_year}")
                    current_year = next_year
                    last_valid_year = next_year
                elif new_year != next_year:
                    self.logger.warning(f"Navigation may have failed (expected {next_year}, got {new_year})")
                    time.sleep(2)
                    new_year = self.extract_year_from_page()
                    current_year = new_year if new_year else next_year
                    if new_year:
                        last_valid_year = new_year
                else:
                    current_year = new_year
                    last_valid_year = new_year

            except Exception as e:
                self.logger.error(f"Error navigating to {next_year}: {e}")
                break

        # Determine final year for download
        final_year = current_year if current_year else last_valid_year + 1

        # Wait for all charts and data to fully load on the latest year page
        self.logger.info(f"Waiting for charts and data to fully load on year {final_year}...")
        print(f"\nWaiting for charts and data to fully load...")
        time.sleep(5)  # Additional wait to ensure all data is loaded

        # Now download the accumulated data
        print(f"Downloading data for year {final_year}...")

        # Download using the final year
        year_before_download = self.current_year_on_page
        self.current_year_on_page = final_year  # Temporarily set for download
        result = self.download_file_for_current_year(state_name=None)
        self.current_year_on_page = year_before_download  # Restore

        return result

    def download_data(self):
        """
        Main method to download data files.
        Returns list of downloaded file info.
        """

        try:
            self.setup_driver()
            self.navigate_to_start_page()
            self.wait_for_page_load()

            print(f"\n{'='*70}")
            if config.TARGET_YEARS is None:
                print(f"Mode: Navigate to latest year and download")
            else:
                print(f"Mode: Download specific years")
            print(f"{'='*70}\n")

            downloaded_files = []

            if config.TARGET_YEARS is None:
                # Navigate to latest year, then download once
                file_info = self.navigate_to_latest_year_and_download()

                if file_info:
                    downloaded_files.append(file_info)
                    print(f"\n  [OK] Downloaded: {os.path.basename(file_info['file_path'])}")
                else:
                    print(f"\n  [FAILED] Download failed")

            else:
                # Original behavior for specific years
                target_years = config.TARGET_YEARS if config.TARGET_YEARS == 'ALL' else config.TARGET_YEARS
                if target_years == 'ALL':
                    target_years = list(range(config.START_YEAR, config.CURRENT_YEAR + 1))

                for year_idx, year in enumerate(target_years, 1):
                    print(f"\n[Year {year_idx}/{len(target_years)}] Processing year {year}")
                    print("-" * 70)

                    # Navigate to year
                    if not self.navigate_to_year(year):
                        print(f"[FAILED] Could not navigate to year {year}")
                        if config.CONTINUE_ON_ERROR:
                            continue
                        else:
                            break

                    # Download
                    file_info = self.download_file_for_current_year(state_name=None)

                    if file_info:
                        downloaded_files.append(file_info)
                        print(f"  [OK] {os.path.basename(file_info['file_path'])}")
                    else:
                        print(f"  [FAILED] Download failed")

                    time.sleep(config.DOWNLOAD_DELAY)

            print(f"\n{'='*70}")
            print(f"Download complete: {len(downloaded_files)} file(s) downloaded")
            print(f"{'='*70}\n")

            return downloaded_files

        finally:
            if self.driver:
                self.driver.quit()
                self.logger.info("Browser closed")


def main():
    """Test the downloader"""
    from logger_setup import setup_logging
    setup_logging()

    downloader = EUCTFDownloader()
    results = downloader.download_data()

    print("\nDownloaded files:")
    for result in results:
        state_label = f"[{result['state']}]" if result['state'] else ""
        print(f"  {result['year']} {state_label}: {result['file_path']}")


if __name__ == '__main__':
    main()
