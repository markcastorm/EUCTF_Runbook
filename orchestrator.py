# !/usr/bin/env python3
# orchestrator.py
# Main orchestrator for EUROCONTROL Daily Traffic data collection

import os
import sys
from datetime import datetime
import config
from logger_setup import setup_logging
from scraper import EUCTFDownloader
from parser import EUCTFCSVParser
from file_generator import EUCTFFileGenerator
import logging

logger = logging.getLogger(__name__)


def print_banner():
    """Print a welcome banner"""
    print("\n" + "="*70)
    print(" EUROCONTROL Daily Traffic Variation Data Collection System")
    print(" European Union Flight Traffic - Daily Time Series")
    print("="*70 + "\n")


def print_configuration():
    """Print current configuration"""
    print("Configuration:")
    print("-" * 70)

    if config.TARGET_YEARS is None:
        mode = "Latest year (automatic)"
    elif config.TARGET_YEARS == 'ALL':
        mode = f"All years ({config.START_YEAR} to {config.CURRENT_YEAR})"
    else:
        mode = f"Years: {', '.join(map(str, config.TARGET_YEARS))}"

    print(f"  Mode: {mode}")
    print(f"  Source: {config.START_URL}")

    if config.TARGET_STATES:
        print(f"  States: {', '.join(config.TARGET_STATES)}")
    else:
        print(f"  States: All (default aggregate)")

    print(f"  Output: {config.OUTPUT_DIR}")
    print(f"  Downloads: {config.DOWNLOAD_DIR}")
    print(f"  Timestamp: {config.RUN_TIMESTAMP}")
    print("-" * 70 + "\n")


def main():
    """Main execution flow"""

    try:
        # Setup logging
        setup_logging()

        print_banner()
        print_configuration()

        # Step 1: Download CSV files
        print("STEP 1: Downloading CSV files from EUROCONTROL dashboard")
        print("="*70)

        downloader = EUCTFDownloader()
        downloaded_files = downloader.download_data()

        if not downloaded_files:
            logger.error("No files were downloaded")
            print("\n[ERROR] No files were downloaded. Exiting.")
            sys.exit(1)

        print(f"\n[SUCCESS] Downloaded {len(downloaded_files)} file(s)\n")
        logger.info(f"Downloaded {len(downloaded_files)} CSV files")

        # Step 2: Parse CSV files
        print("\nSTEP 2: Parsing CSV files")
        print("="*70 + "\n")

        parser = EUCTFCSVParser()
        parsed_data = []

        for i, file_info in enumerate(downloaded_files, 1):
            csv_path = file_info['file_path']
            year = file_info['year']
            state = file_info.get('state', 'All states')

            print(f"[{i}/{len(downloaded_files)}] Parsing {year} ({state})...")
            logger.info(f"Parsing CSV for year {year}, state {state}: {csv_path}")

            # Parse the CSV
            result = parser.parse_csv(csv_path)

            if result:
                parsed_data.append(result)

                # Display extracted data summary
                print(f"  Year: {result['year']}")
                print(f"  State: {result.get('state', 'N/A')}")
                print(f"  Records: {result['row_count']}")
                print(f"  Date range: {result['date_range']['start']} to {result['date_range']['end']}")
                print(f"  [SUCCESS] Parsing complete\n")
                logger.info(f"Successfully parsed {year} - {result['row_count']} records")
            else:
                print(f"  [FAILED] Failed to parse CSV\n")
                logger.error(f"Failed to parse {year}")

        if not parsed_data:
            logger.error("No data was extracted from CSV files")
            print("\n[ERROR] No data was extracted from CSV files. Exiting.")
            sys.exit(1)

        print(f"[SUCCESS] Successfully parsed {len(parsed_data)} file(s)\n")
        logger.info(f"Successfully parsed {len(parsed_data)} CSV files")

        # Step 3: Generate output files
        print("\nSTEP 3: Generating CSV output files")
        print("="*70 + "\n")

        generator = EUCTFFileGenerator()
        output_files = generator.generate_files(parsed_data, config.OUTPUT_DIR)

        # Step 4: Summary
        print("\n" + "="*70)
        print(" EXECUTION COMPLETE")
        print("="*70 + "\n")

        print("Summary:")
        print(f"  Files processed: {len(parsed_data)}")

        # Get year range
        years = sorted(list(set([d['year'] for d in parsed_data if d.get('year')])))
        if len(years) == 1:
            print(f"  Year: {years[0]}")
        elif len(years) > 1:
            print(f"  Year range: {years[0]} to {years[-1]}")

        print(f"  Entities/States: {len(output_files['entities'])}")
        print(f"  Time series: {output_files['time_series_count']}")
        print()

        print("Output files:")
        print(f"  DATA CSV: {os.path.basename(output_files['data_file'])}")
        print(f"  ZIP:      {os.path.basename(output_files['zip_file'])}")
        print()

        print(f"Output directory: {os.path.dirname(output_files['data_file'])}")
        print(f"Latest files: {config.LATEST_OUTPUT_DIR}")
        print()

        # Show sample entities
        if len(output_files['entities']) <= 10:
            print(f"Entities: {', '.join(output_files['entities'])}")
        else:
            print(f"Entities (first 10): {', '.join(output_files['entities'][:10])}, ...")

        print()
        print("="*70 + "\n")

        logger.info("Orchestrator completed successfully")

        return 0

    except KeyboardInterrupt:
        print("\n\n[INTERRUPTED] Process interrupted by user")
        logger.warning("Process interrupted by user")
        sys.exit(130)

    except Exception as e:
        print(f"\n[ERROR] An unexpected error occurred: {e}")
        logger.exception("Unexpected error in orchestrator")
        sys.exit(1)


if __name__ == '__main__':
    sys.exit(main())
