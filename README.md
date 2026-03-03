# EUROCONTROL Daily Traffic Variation Data Collection System

Automated data collection and extraction system for EUROCONTROL Daily Traffic Variation dashboard.

## Overview

This system automatically:
1. Navigates the EUROCONTROL Daily Traffic Variation dashboard
2. Downloads daily flight traffic CSV files for European states
3. Parses and aggregates data from multiple years
4. Generates Excel DATA and META files in standardized format

## Project Structure

```
EUCTF_Runbook/
├── config.py              # Configuration (URLs, selectors, output structure)
├── logger_setup.py        # Logging configuration
├── scraper.py             # Web scraping and CSV downloading
├── parser.py              # CSV parsing and data extraction
├── file_generator.py      # Excel file generation
├── orchestrator.py        # Main workflow coordinator
├── downloads/             # Downloaded CSVs (timestamped)
├── output/                # Generated Excel files (timestamped)
│   └── latest/            # Latest output files
├── logs/                  # Execution logs (timestamped)
└── bin/                   # Test/debug files (archived)
```

## Requirements

- Python 3.8+
- Chrome browser (for Selenium)
- Required packages: selenium, pandas, xlwt, requests

## Installation

```bash
pip install -r requirements.txt
```

Or install packages individually:

```bash
pip install selenium pandas xlwt requests
```

## Usage

### Run Full Workflow (Download + Parse + Generate)

```bash
python orchestrator.py
```

This will:
- Navigate EUROCONTROL dashboard starting from 2020
- Download CSV files for target years using button navigation
- Parse all CSV data
- Generate DATA, META, and ZIP files
- Save to timestamped and 'latest' folders

### Configuration

Edit [config.py](config.py:1) to configure:

```python
# Target years
TARGET_YEARS = None  # None = latest year only, 'ALL' = all years, [2024, 2025] = specific years

# Target states (None = all states aggregate)
TARGET_STATES = None  # or ['Albania', 'Austria', ...]

# Browser mode
HEADLESS_MODE = False  # Set to True for production

# Starting URL (always 2020 page)
START_URL = 'https://www.eurocontrol.int/Economics/2020-DailyTrafficVariation-States.html'
```

## Navigation Flow

The scraper uses a sequential button-clicking approach:

1. **Start**: Navigate to 2020 page
2. **Detect Year**: Extract current year from page title "Daily Traffic Variation - States (YYYY)"
3. **Navigate Forward**: Click "Back to 2021", "Back to 2022", etc. buttons sequentially
4. **Download**: Click "Download" button to get CSV for each year
5. **Repeat**: Continue until target years are reached

Example button progression:
- 2020 page → Click "Back to 2021" →
- 2021 page → Click "Back to 2022" →
- 2022 page → Click "Back to 2023" →
- etc.

## Output Files

The system generates three files:

1. **EUCTF_DATA_YYYYMMDD_HHMMSS.xls**
   - Daily time series data with dates in rows
   - Multiple columns for each entity/state and metric combination
   - 6 metrics per entity: Flights, Flights 7DMA, % vs 2019 (Daily & 7DMA), % vs Previous Year (Daily & 7DMA)

2. **EUCTF_META_YYYYMMDD_HHMMSS.xls**
   - Metadata for all time series
   - Includes codes, descriptions, frequency, multiplier, etc.

3. **EUCTF_YYYYMMDD_HHMMSS.zip**
   - Combined archive of DATA and META files

All files are also copied to `output/latest/` for easy access.

## Data Extracted

### Daily Metrics (per entity/state):

- **Flights**: Daily number of flights
- **Flights (7-day moving average)**: Smoothed flight count
- **% vs 2019 (Daily)**: Daily comparison to 2019 baseline
- **% vs 2019 (7-day MA)**: 7-day MA comparison to 2019
- **% vs Previous Year (Daily)**: Daily year-over-year comparison
- **% vs Previous Year (7-day MA)**: 7-day MA year-over-year comparison

### European States:

Albania, Armenia, Austria, Azerbaijan, Belgium, Bosnia and Herzegovina, Bulgaria, Croatia, Cyprus, Czech Republic, Denmark, Estonia, Finland, France, Georgia, Germany, Greece, Hungary, Iceland, Ireland, Italy, Kosovo, Latvia, Lithuania, Luxembourg, Malta, Moldova, Monaco, Montenegro, Netherlands, North Macedonia, Norway, Poland, Portugal, Romania, Serbia, Slovakia, Slovenia, Spain, Sweden, Switzerland, Turkey, Ukraine, United Kingdom, Total Network Manager Area

## Logging

Logs are saved in timestamped folders: `logs/YYYYMMDD_HHMMSS/`

- Console: INFO level
- File: DEBUG level
- Third-party libraries (selenium, urllib3): WARNING level

## Architecture Pattern

This runbook follows the proven CHEF_NOVARTIS architecture:

### 1. **Orchestrator-Driven Workflow**
- [orchestrator.py](orchestrator.py:1) coordinates all steps
- Clear progress reporting with banners
- Robust error handling

### 2. **Centralized Configuration**
- [config.py](config.py:1) - Single source of truth
- All URLs, selectors, and settings in one place
- Timestamped folder management

### 3. **Modular Components**
- **[scraper.py](scraper.py:1)**: Selenium web scraping with button navigation
- **[parser.py](parser.py:1)**: CSV data extraction and validation
- **[file_generator.py](file_generator.py:1)**: Excel DATA/META generation
- **[logger_setup.py](logger_setup.py:1)**: Centralized logging setup

### 4. **Timestamped Outputs**
- Organized folders: `downloads/YYYYMMDD_HHMMSS/`, `output/YYYYMMDD_HHMMSS/`
- "Latest" folder for easy access to most recent data

## Troubleshooting

### Download fails
- Check internet connection
- Verify EUROCONTROL website is accessible
- Check Chrome/chromedriver compatibility
- Increase `WAIT_TIMEOUT` in [config.py](config.py:1)

### Navigation fails (stuck on wrong year)
- Increase `AJAX_WAIT_TIME` for slower connections
- Check button selectors in [config.py](config.py:1)
- Verify page title format hasn't changed

### Parser fails
- Verify CSV structure matches expected columns
- Check `CSV_COLUMNS` definition in [config.py](config.py:1)
- Review DEBUG logs for specific errors

### Missing data
- Check download directory for CSV files
- Verify CSV files are not empty
- Review logs for parsing errors

## Development Notes

### Testing Individual Components

**Test Scraper:**
```bash
python scraper.py
```

**Test Parser:**
```bash
python parser.py path/to/file.csv
```

**Test File Generator:**
```bash
python file_generator.py path/to/file1.csv path/to/file2.csv
```

### Configuration Modes

**Latest Year Only:**
```python
TARGET_YEARS = None
```

**All Years (2020-current):**
```python
TARGET_YEARS = 'ALL'
```

**Specific Years:**
```python
TARGET_YEARS = [2023, 2024, 2025]
```

**Specific States:**
```python
TARGET_STATES = ['Albania', 'Austria', 'Germany']
```

## Time Series Code Format

Format: `ENTITY.METRIC.FREQUENCY@DATASET`

Examples:
- `ALBANIA.FLIGHTS.D@EUCTF` - Albania daily flights
- `GERMANY.FLIGHTS_7DMA.D@EUCTF` - Germany 7-day moving average
- `FRANCE.PCT_VS_2019_DAILY.D@EUCTF` - France daily % vs 2019

## License

Proprietary - EUROCONTROL Daily Traffic Data Collection

## Author

Created following the CHEF_NOVARTIS runbook pattern.
Built by AfricaAI for SIMBA data collection project.

## Version

1.0.0 - Initial release (January 2025)
