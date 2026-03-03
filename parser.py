# parser.py
# Parse CSV files from EUROCONTROL Daily Traffic Variation

import csv
import logging
import os
import pandas as pd
from datetime import datetime
import config

logger = logging.getLogger(__name__)


class EUCTFCSVParser:
    """Parses CSV files from EUROCONTROL Daily Traffic Variation"""

    def __init__(self):
        self.debug = config.DEBUG_MODE
        self.logger = logger

    def parse_csv(self, file_path):
        """
        Parse a data file (CSV or XLSX) and extract all data.

        Args:
            file_path: Path to CSV or XLSX file

        Returns:
            Dict with year, state, and data records
        """

        self.logger.info(f"\nParsing file: {file_path}")

        if not os.path.exists(file_path):
            self.logger.error(f"File not found: {file_path}")
            return None

        try:
            # Determine file type and read accordingly
            file_ext = os.path.splitext(file_path)[1].lower()

            if file_ext == '.xlsx':
                # Read Excel file - specifically the "Data" sheet
                df = pd.read_excel(file_path, sheet_name='Data', engine='openpyxl')
                self.logger.info(f"Excel file loaded from 'Data' sheet: {len(df)} rows, {len(df.columns)} columns")
            elif file_ext == '.csv':
                # Read CSV file
                df = pd.read_csv(
                    file_path,
                    encoding=config.CSV_ENCODING,
                    delimiter=config.CSV_DELIMITER
                )
                self.logger.info(f"CSV file loaded: {len(df)} rows, {len(df.columns)} columns")
            else:
                self.logger.error(f"Unsupported file type: {file_ext}")
                return None

            # Validate columns
            if config.VALIDATE_CSV_COLUMNS:
                missing_columns = self.validate_columns(df.columns.tolist())
                if missing_columns and config.REQUIRE_ALL_COLUMNS:
                    self.logger.error(f"Missing required columns: {missing_columns}")
                    return None
                elif missing_columns:
                    self.logger.warning(f"Missing optional columns: {missing_columns}")

            # Extract metadata from filename or data
            file_info = self.extract_file_metadata(file_path, df)

            # Convert DataFrame to list of dicts for easier processing
            records = df.to_dict('records')

            # Clean and validate data
            cleaned_records = self.clean_data_records(records)

            result = {
                'year': file_info.get('year'),
                'state': file_info.get('state'),
                'file_path': file_path,
                'records': cleaned_records,
                'row_count': len(cleaned_records),
                'date_range': self.get_date_range(cleaned_records)
            }

            self.logger.info(f"Parsed {len(cleaned_records)} records")
            self.logger.info(f"Date range: {result['date_range']['start']} to {result['date_range']['end']}")

            return result

        except Exception as e:
            self.logger.error(f"Error parsing CSV: {e}")
            return None

    def validate_columns(self, columns):
        """
        Validate that expected columns are present.
        Returns list of missing columns.
        """

        missing = []
        for expected_col in config.CSV_COLUMNS:
            if expected_col not in columns:
                missing.append(expected_col)

        if missing:
            self.logger.debug(f"Missing columns: {missing}")
        else:
            self.logger.debug("All expected columns present")

        return missing

    def extract_file_metadata(self, file_path, df):
        """
        Extract year and state from filename or data.
        Returns dict with metadata.
        """

        metadata = {'year': None, 'state': None}

        # Try to extract from filename (e.g., EUCTF_2020_Albania.xlsx)
        import re
        filename = os.path.basename(file_path)

        # Extract year from filename
        year_match = re.search(r'(\d{4})', filename)
        if year_match:
            metadata['year'] = int(year_match.group(1))
            self.logger.debug(f"Extracted year from filename: {metadata['year']}")

        # Extract state from filename
        state_match = re.search(r'_([A-Za-z_]+)\.(csv|xlsx)', filename)
        if state_match:
            state_name = state_match.group(1).replace('_', ' ')
            metadata['state'] = state_name
            self.logger.debug(f"Extracted state from filename: {metadata['state']}")

        # If not in filename, try to extract from data
        if metadata['year'] is None and 'Day' in df.columns and len(df) > 0:
            # Parse date from first row
            try:
                first_date = pd.to_datetime(df['Day'].iloc[0])
                metadata['year'] = first_date.year
                self.logger.debug(f"Extracted year from data: {metadata['year']}")
            except:
                pass

        if metadata['state'] is None and 'Entity' in df.columns and len(df) > 0:
            # Get state from first row
            metadata['state'] = df['Entity'].iloc[0]
            self.logger.debug(f"Extracted state from data: {metadata['state']}")

        return metadata

    def clean_data_records(self, records):
        """
        Clean and validate data records.
        Returns list of cleaned records.
        """

        cleaned = []

        for record in records:
            try:
                # Clean percentage values (remove % sign if present, convert to decimal)
                for key in record.keys():
                    if 'vs 2019' in key or 'vs Previous Year' in key:
                        if pd.notna(record[key]):
                            # Convert percentage string to float
                            value = record[key]
                            if isinstance(value, str):
                                value = value.replace('%', '').strip()
                            try:
                                # Already decimal form (e.g., 0.177 for 17.7%)
                                record[key] = float(value)
                            except:
                                record[key] = None

                # Clean numeric values
                for key in ['Flights', 'Flights (7-day moving average)', 'Flights 2019 (Reference)', 'Flights Previous Year']:
                    if key in record and pd.notna(record[key]):
                        try:
                            record[key] = float(record[key])
                        except:
                            record[key] = None

                # Validate date
                if 'Day' in record and pd.notna(record['Day']):
                    try:
                        # Ensure date is in proper format
                        date_obj = pd.to_datetime(record['Day'])
                        record['Day'] = date_obj.strftime(config.DATE_FORMAT_OUTPUT)
                    except:
                        self.logger.warning(f"Invalid date: {record.get('Day')}")

                cleaned.append(record)

            except Exception as e:
                self.logger.warning(f"Error cleaning record: {e}")
                continue

        return cleaned

    def get_date_range(self, records):
        """
        Get the date range from records.
        Returns dict with start and end dates.
        """

        if not records:
            return {'start': None, 'end': None}

        dates = []
        for record in records:
            if 'Day' in record and record['Day']:
                try:
                    date_obj = pd.to_datetime(record['Day'])
                    dates.append(date_obj)
                except:
                    pass

        if dates:
            return {
                'start': min(dates).strftime(config.DATE_FORMAT_OUTPUT),
                'end': max(dates).strftime(config.DATE_FORMAT_OUTPUT)
            }
        else:
            return {'start': None, 'end': None}

    def aggregate_data_by_entity(self, parsed_files):
        """
        Aggregate data from multiple files by entity (state).
        Useful for combining data from multiple years.

        Args:
            parsed_files: List of parsed file dicts

        Returns:
            Dict organized by entity/state
        """

        self.logger.info("Aggregating data by entity...")

        aggregated = {}

        for file_data in parsed_files:
            year = file_data['year']
            state = file_data.get('state', 'Unknown')
            records = file_data['records']

            # Group by entity within each file
            for record in records:
                entity = record.get('Entity', state)

                if entity not in aggregated:
                    aggregated[entity] = {
                        'entity': entity,
                        'years': [],
                        'records': []
                    }

                if year and year not in aggregated[entity]['years']:
                    aggregated[entity]['years'].append(year)

                aggregated[entity]['records'].append(record)

        # Sort years and records for each entity
        for entity in aggregated:
            aggregated[entity]['years'].sort()
            aggregated[entity]['records'].sort(key=lambda x: x.get('Day', ''))

        self.logger.info(f"Aggregated data for {len(aggregated)} entities")

        return aggregated

    def get_unique_entities(self, parsed_files):
        """
        Get list of unique entities/states from parsed files.
        """

        entities = set()

        for file_data in parsed_files:
            for record in file_data['records']:
                entity = record.get('Entity')
                if entity:
                    entities.add(entity)

        return sorted(list(entities))


def main():
    """Test the parser with a sample CSV"""
    import sys
    from logger_setup import setup_logging

    setup_logging()

    if len(sys.argv) < 2:
        print("Usage: python parser.py <csv_file>")
        sys.exit(1)

    csv_file = sys.argv[1]
    parser = EUCTFCSVParser()
    result = parser.parse_csv(csv_file)

    if result:
        print(f"\nYear: {result['year']}")
        print(f"State: {result['state']}")
        print(f"Records: {result['row_count']}")
        print(f"Date range: {result['date_range']['start']} to {result['date_range']['end']}")

        # Show sample records
        print(f"\nSample records (first 5):")
        for i, record in enumerate(result['records'][:5], 1):
            print(f"\n{i}. {record.get('Entity')} - {record.get('Day')}")
            print(f"   Flights: {record.get('Flights')}")
            print(f"   % vs 2019: {record.get('% vs 2019 (Daily)')}")


if __name__ == '__main__':
    main()
