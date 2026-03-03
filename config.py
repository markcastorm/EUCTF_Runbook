# config.py
# EUROCONTROL Daily Traffic Variation Data Collection Configuration

import os
from datetime import datetime

# =============================================================================
# DATA SOURCE CONFIGURATION
# =============================================================================

# EUROCONTROL Daily Traffic Variation Dashboard
# Start with 2020 page and navigate using "Back to" buttons
START_URL = 'https://www.eurocontrol.int/Economics/2020-DailyTrafficVariation-States.html'

PROVIDER_NAME = 'EUROCONTROL'
DATASET_NAME = 'EUCTF'  # European Union Daily Traffic Flights
COUNTRY = 'European Union'
DATA_TYPE = 'Daily Flight Traffic'

# =============================================================================
# TIMESTAMPED FOLDERS CONFIGURATION
# =============================================================================

# Generate timestamp for this run (format: YYYYMMDD_HHMMSS)
RUN_TIMESTAMP = datetime.now().strftime('%Y%m%d_%H%M%S')

# Use timestamped folders to avoid conflicts between runs
USE_TIMESTAMPED_FOLDERS = True

# =============================================================================
# PROCESSING CONFIGURATION
# =============================================================================

# Target years for data extraction
# Set to None to auto-detect and extract latest year only
# Set to 'ALL' to extract all years from 2020 to current
# Format: [2020, 2021, 2022] for specific years
TARGET_YEARS = None  # Options: None (latest only), 'ALL', [2024, 2025], etc.

# Starting year (always 2020 for EUROCONTROL data)
START_YEAR = 2020

# Current year will be auto-detected from system date
CURRENT_YEAR = datetime.now().year

# Target states/entities for extraction
# Set to None for all states
TARGET_STATES = None  # Options: None (all), ['Albania', 'Austria'], etc.

# =============================================================================
# EUROPEAN STATES LIST
# =============================================================================

# List of European states in EUROCONTROL data
EUROPEAN_STATES = [
    'Albania', 'Armenia', 'Austria', 'Azerbaijan', 'Belgium', 'Bosnia and Herzegovina',
    'Bulgaria', 'Croatia', 'Cyprus', 'Czech Republic', 'Denmark', 'Estonia',
    'Finland', 'France', 'Georgia', 'Germany', 'Greece', 'Hungary',
    'Iceland', 'Ireland', 'Italy', 'Kosovo', 'Latvia', 'Lithuania',
    'Luxembourg', 'Malta', 'Moldova', 'Monaco', 'Montenegro', 'Netherlands',
    'North Macedonia', 'Norway', 'Poland', 'Portugal', 'Romania', 'Serbia',
    'Slovakia', 'Slovenia', 'Spain', 'Sweden', 'Switzerland', 'Turkey',
    'Ukraine', 'United Kingdom',
    'Total Network Manager Area'  # Aggregate total
]

# =============================================================================
# WEB SCRAPING SELECTORS
# =============================================================================

SELECTORS = {
    # Main page title (to verify year)
    'page_title': 'h2',  # Contains "Daily Traffic Variation - States (YYYY)"

    # State/Entity selector dropdown
    'state_dropdown': 'select',
    'state_option': 'option',

    # Year navigation buttons
    # Pattern: <button onclick="ButtonBackTo2021()">Back to 2021</button>
    'back_to_button': 'button.btn-info',  # Navigation buttons are btn-info class
    'all_buttons': 'button',

    # Download button
    'download_button': 'button.btn-secondary',  # Download button has btn-secondary class
    # onclick="ButtonDownload()"

    # Time range buttons
    'time_range_buttons': 'button.btn-primary',  # From 1 January, From 1 March, etc.

    # Data table container
    'table_container': 'div#MyTable1_div',
    'data_table': 'table.google-visualization-table-table',
    'table_rows': 'tr',
    'table_cells': 'td',

    # Loading indicators
    'loading_spinner': '.loading, .spinner',
}

# =============================================================================
# NAVIGATION PATTERNS
# =============================================================================

# Button onclick patterns for navigation
BUTTON_ONCLICK_PATTERNS = {
    'back_to_year': 'ButtonBackTo{year}()',  # e.g., ButtonBackTo2021()
    'download': 'ButtonDownload()',
    'copy_images': 'CopyAllImages()',
    'about': 'About()',
    'from_january': 'ButtonFromJanuary()',
    'from_march': 'ButtonFromMarch()',
    'from_june': 'ButtonFromJune()',
    'from_september': 'ButtonFromSeptember()',
}

# Button text patterns for year navigation
YEAR_BUTTON_TEXT_PATTERN = 'Back to {year}'

# =============================================================================
# CSV DATA STRUCTURE
# =============================================================================

# Expected CSV columns from EUROCONTROL data
CSV_COLUMNS = [
    'Entity',                                    # State name
    'Week',                                      # Week number
    'Day',                                       # Date (YYYY-MM-DD)
    'Flights',                                   # Number of flights
    'Flights (7-day moving average)',           # 7-day MA
    'Day 2019',                                  # Reference date 2019
    'Flights 2019 (Reference)',                 # Reference flights
    '% vs 2019 (Daily)',                        # Daily comparison vs 2019
    '% vs 2019 (7-day Moving Average)',         # 7-day MA comparison vs 2019
    'Day Previous Year',                         # Previous year date
    'Flights Previous Year',                    # Previous year flights
    '% vs Previous Year (Daily)',               # Daily comparison vs previous year
    '% vs Previous Year (7-day Moving Average)' # 7-day MA comparison vs previous year
]

# =============================================================================
# OUTPUT COLUMN STRUCTURE (for Excel DATA file)
# =============================================================================

# Time series codes structure: ENTITY.METRIC.FREQUENCY@DATASET
# Example: ALBANIA.FLIGHTS.D@EUCTF (Albania daily flights)

OUTPUT_METRICS = [
    {
        'metric': 'FLIGHTS',
        'description': 'Daily number of flights',
        'source_column': 'Flights',
        'unit': 'Number of flights',
        'multiplier': 0.0
    },
    {
        'metric': 'FLIGHTS_7DMA',
        'description': 'Flights (7-day moving average)',
        'source_column': 'Flights (7-day moving average)',
        'unit': 'Number of flights',
        'multiplier': 0.0
    },
    {
        'metric': 'PCT_VS_2019_DAILY',
        'description': '% vs 2019 (Daily)',
        'source_column': '% vs 2019 (Daily)',
        'unit': 'Percentage',
        'multiplier': 0.0
    },
    {
        'metric': 'PCT_VS_2019_7DMA',
        'description': '% vs 2019 (7-day Moving Average)',
        'source_column': '% vs 2019 (7-day Moving Average)',
        'unit': 'Percentage',
        'multiplier': 0.0
    },
    {
        'metric': 'PCT_VS_PREV_YEAR_DAILY',
        'description': '% vs Previous Year (Daily)',
        'source_column': '% vs Previous Year (Daily)',
        'unit': 'Percentage',
        'multiplier': 0.0
    },
    {
        'metric': 'PCT_VS_PREV_YEAR_7DMA',
        'description': '% vs Previous Year (7-day Moving Average)',
        'source_column': '% vs Previous Year (7-day Moving Average)',
        'unit': 'Percentage',
        'multiplier': 0.0
    }
]

# =============================================================================
# METADATA STANDARD FIELDS
# =============================================================================

METADATA_DEFAULTS = {
    'FREQUENCY': 'D',  # Daily
    'AGGREGATION_TYPE': 'END_OF_PERIOD',
    'UNIT_TYPE': 'LEVEL',
    'DATA_TYPE': 'TRAFFIC',
    'DATA_UNIT': 'Flights',
    'SEASONALLY_ADJUSTED': 'NSA',
    'ANNUALIZED': False,
    'PROVIDER_MEASURE_URL': START_URL,
    'PROVIDER': 'AfricaAI',
    'SOURCE': 'EUROCONTROL',
    'SOURCE_DESCRIPTION': PROVIDER_NAME,
    'COUNTRY': COUNTRY,
    'DATASET': DATASET_NAME
}

# Metadata file columns
METADATA_COLUMNS = [
    'CODE',
    'DESCRIPTION',
    'FREQUENCY',
    'MULTIPLIER',
    'AGGREGATION_TYPE',
    'UNIT_TYPE',
    'DATA_TYPE',
    'DATA_UNIT',
    'SEASONALLY_ADJUSTED',
    'ANNUALIZED',
    'PROVIDER_MEASURE_URL',
    'PROVIDER',
    'SOURCE',
    'SOURCE_DESCRIPTION',
    'COUNTRY',
    'DATASET'
]

# =============================================================================
# DATE FORMATS
# =============================================================================

DATE_FORMAT_INPUT = '%Y-%m-%d'  # CSV format: 2025-10-01
DATE_FORMAT_OUTPUT = '%Y-%m-%d'  # Daily format (YYYY-MM-DD)
DATETIME_FORMAT_META = '%Y-%m-%d %H:%M:%S'
FILENAME_DATE_FORMAT = '%Y%m%d'

# =============================================================================
# BROWSER CONFIGURATION
# =============================================================================

HEADLESS_MODE = False  # Set to True for production - currently False for debugging
DEBUG_MODE = True
WAIT_TIMEOUT = 30  # Increased for dynamic content
PAGE_LOAD_DELAY = 5  # Wait for JavaScript to render
DOWNLOAD_WAIT_TIME = 15  # Wait time for CSV download
AJAX_WAIT_TIME = 3  # Wait for AJAX/chart updates after button click

# =============================================================================
# DOWNLOAD CONFIGURATION
# =============================================================================

# Sequential processing (navigate button by button)
PARALLEL_DOWNLOADS = False
DOWNLOAD_DELAY = 2.0  # Seconds between year navigation

# File download detection
FILE_DOWNLOAD_TIMEOUT = 30  # Maximum wait time for file to download
DOWNLOAD_FILE_PATTERN = '*.xlsx'  # Pattern to match downloaded files (XLSX from EUROCONTROL)

# =============================================================================
# OUTPUT CONFIGURATION
# =============================================================================

# Base directories
BASE_DOWNLOAD_DIR = './downloads'
BASE_OUTPUT_DIR = './output'
BASE_LOG_DIR = './logs'

# Apply timestamping if enabled
if USE_TIMESTAMPED_FOLDERS:
    DOWNLOAD_DIR = os.path.join(BASE_DOWNLOAD_DIR, RUN_TIMESTAMP)
    OUTPUT_DIR = os.path.join(BASE_OUTPUT_DIR, RUN_TIMESTAMP)
    LOG_DIR = os.path.join(BASE_LOG_DIR, RUN_TIMESTAMP)
else:
    DOWNLOAD_DIR = BASE_DOWNLOAD_DIR
    OUTPUT_DIR = BASE_OUTPUT_DIR
    LOG_DIR = BASE_LOG_DIR

# Latest folder (always contains most recent extraction)
LATEST_OUTPUT_DIR = os.path.join(BASE_OUTPUT_DIR, 'latest')

# File naming patterns
DATA_FILE_PATTERN = 'EUCTF_DATA_{timestamp}.csv'
ZIP_FILE_PATTERN = 'EUCTF_{timestamp}.zip'

# Log file naming
LOG_FILE_PATTERN = 'euctf_{timestamp}.log'

# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================

# Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_LEVEL = 'DEBUG' if DEBUG_MODE else 'INFO'

# Log format
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_DATE_FORMAT = '%Y-%m-%d %H:%M:%S'

# Console output
LOG_TO_CONSOLE = True
LOG_TO_FILE = True

# =============================================================================
# CSV PARSING CONFIGURATION
# =============================================================================

# CSV parsing options
CSV_ENCODING = 'utf-8'
CSV_DELIMITER = ','
CSV_SKIP_ROWS = 0  # Number of header rows to skip

# Data validation
VALIDATE_CSV_COLUMNS = True
REQUIRE_ALL_COLUMNS = False  # Allow missing optional columns

# =============================================================================
# ERROR HANDLING
# =============================================================================

# Continue processing even if some downloads fail
CONTINUE_ON_ERROR = True

# Maximum retries for download failures
MAX_DOWNLOAD_RETRIES = 3
RETRY_DELAY = 3.0  # Seconds between retries

# Maximum retries for page load failures
MAX_PAGE_LOAD_RETRIES = 2
