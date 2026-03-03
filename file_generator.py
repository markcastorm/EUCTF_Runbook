# file_generator.py
# Generate CSV DATA file for EUROCONTROL Daily Traffic dataset

import os
import csv
import zipfile
import logging
import pandas as pd
from datetime import datetime
import config

logger = logging.getLogger(__name__)


class EUCTFFileGenerator:
    """Generates CSV DATA file from XLSX downloads"""

    def __init__(self):
        self.debug = config.DEBUG_MODE
        self.logger = logger

    def convert_xlsx_to_csv(self, xlsx_path, csv_path):
        """
        Convert XLSX file (Data sheet) directly to CSV.
        No transformation - just saves the exact same data as CSV.

        Args:
            xlsx_path: Path to XLSX file
            csv_path: Path for output CSV file

        Returns:
            Path to created CSV file
        """

        self.logger.info(f"Converting XLSX to CSV: {xlsx_path}")

        try:
            # Read the Data sheet from XLSX
            df = pd.read_excel(xlsx_path, sheet_name='Data', engine='openpyxl')

            self.logger.info(f"Loaded {len(df)} rows, {len(df.columns)} columns from Data sheet")

            # Save directly to CSV without any transformation
            df.to_csv(csv_path, index=False, encoding='utf-8')

            self.logger.info(f"CSV file saved: {csv_path}")

            return csv_path

        except Exception as e:
            self.logger.error(f"Error converting XLSX to CSV: {e}")
            raise

    def create_zip_file(self, data_file, zip_path):
        """
        Create a ZIP file containing the DATA CSV file.

        Args:
            data_file: Path to DATA file
            zip_path: Path for output ZIP file

        Returns:
            Path to created ZIP file
        """

        self.logger.info(f"Creating ZIP file: {zip_path}")

        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # Add file with just its basename (no path)
            zipf.write(data_file, os.path.basename(data_file))

        self.logger.info(f"ZIP file created: {zip_path}")

        return zip_path

    def generate_files(self, parsed_data, output_dir):
        """
        Generate DATA CSV and ZIP files from parsed data.

        Args:
            parsed_data: List of parsed file data (contains file_path to XLSX)
            output_dir: Directory to save output files

        Returns:
            Dict with paths to created files
        """

        # Create output directory
        os.makedirs(output_dir, exist_ok=True)

        if not parsed_data:
            self.logger.error("No parsed data provided")
            raise ValueError("No parsed data to generate files from")

        # Get the XLSX file path from first parsed data entry
        xlsx_file = parsed_data[0]['file_path']

        self.logger.info(f"Generating files from: {xlsx_file}")

        # Generate filenames with timestamp
        timestamp = config.RUN_TIMESTAMP
        data_filename = config.DATA_FILE_PATTERN.format(timestamp=timestamp)
        zip_filename = config.ZIP_FILE_PATTERN.format(timestamp=timestamp)

        data_path = os.path.join(output_dir, data_filename)
        zip_path = os.path.join(output_dir, zip_filename)

        # Convert XLSX to CSV (direct conversion, no transformation)
        self.convert_xlsx_to_csv(xlsx_file, data_path)

        # Create ZIP file
        zip_file = self.create_zip_file(data_path, zip_path)

        # Also copy to 'latest' folder
        latest_dir = config.LATEST_OUTPUT_DIR
        os.makedirs(latest_dir, exist_ok=True)

        latest_data_path = os.path.join(latest_dir, f"EUCTF_DATA_latest.csv")
        latest_zip_path = os.path.join(latest_dir, f"EUCTF_latest.zip")

        # Copy to latest folder
        import shutil
        shutil.copy2(data_path, latest_data_path)
        shutil.copy2(zip_path, latest_zip_path)

        self.logger.info("Files also copied to 'latest' folder")

        # Get entity count from the CSV
        try:
            df = pd.read_csv(data_path)
            entities = df['Entity'].unique().tolist() if 'Entity' in df.columns else []
            row_count = len(df)
        except:
            entities = []
            row_count = 0

        return {
            'data_file': data_path,
            'zip_file': zip_file,
            'latest_data': latest_data_path,
            'latest_zip': latest_zip_path,
            'entities': entities,
            'time_series_count': len(entities)  # Just count entities for summary
        }


def main():
    """Test the file generator"""
    import sys
    from logger_setup import setup_logging

    setup_logging()

    if len(sys.argv) < 2:
        print("Usage: python file_generator.py <xlsx_file>")
        sys.exit(1)

    xlsx_file = sys.argv[1]

    if not os.path.exists(xlsx_file):
        print(f"Error: File not found: {xlsx_file}")
        sys.exit(1)

    generator = EUCTFFileGenerator()

    # Mock parsed data
    parsed_data = [{'file_path': xlsx_file, 'year': 2026}]

    output_files = generator.generate_files(parsed_data, config.OUTPUT_DIR)

    print(f"\nGenerated files:")
    print(f"  DATA CSV: {output_files['data_file']}")
    print(f"  ZIP:      {output_files['zip_file']}")


if __name__ == '__main__':
    main()
