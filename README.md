# CSV to SQLite Converter

This Python script converts CSV files from intraday market data into organized SQLite databases.

## Features

- Automatically detects expiry folders and day folders
- Creates separate SQLite databases for each day
- Organizes data by type (5S, min_fno, stks, tick_fno)
- Handles different CSV formats and data structures
- Provides detailed logging for monitoring the conversion process

## Directory Structure

The script expects the following directory structure:
```
base_directory/
├── 07 Aug Exp/
│   └── 06 Aug/
│       ├── 5S/
│       │   ├── nse_nifty50_index_min.csv
│       │   ├── nse_nifty2580724400ce_min.csv
│       │   └── ...
│       ├── min_fno/
│       │   ├── nse_nifty50_index_min.csv
│       │   └── ...
│       ├── stks/
│       │   ├── ADANIENT_EQ.csv
│       │   └── ...
│       └── tick_fno/
│           ├── 24400CE.csv
│           └── ...
```

## Output Structure

The script will create SQLite databases with the following structure:
```
base_directory/
├── 07 Aug Exp/
│   └── 06 Aug/
│       └── 07_Aug_Exp_06_Aug.db  # SQLite database for this day
```

Each database will contain tables organized by data type:
- `five_sec_*` - 5-second interval data
- `min_fno_*` - minute-level F&O data
- `stks_*` - stock data
- `tick_fno_*` - tick-level F&O data

## Installation

1. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Place the script in the same directory as your expiry folders
2. Run the script:
```bash
python csv_to_sqlite_converter.py
```

The script will:
- Automatically detect all expiry folders (containing "Exp" in the name)
- Process each day folder within the expiry folders
- Create SQLite databases for each day
- Import all CSV data into organized tables

## Logging

The script provides detailed logging output showing:
- Progress through folders and files
- Success/failure of database and table creation
- Number of rows imported for each table
- Any errors encountered during processing

## Database Schema

The script automatically infers table schemas from the CSV files. Common columns include:
- `symbol` - Trading symbol
- `timestamp` - Timestamp (converted to datetime)
- `open`, `high`, `low`, `close` - OHLC prices
- `volume` - Trading volume
- `oi` - Open interest (for F&O data)
- `price`, `qty`, `trnvr`, `cum_trnvr` - For tick data

## Error Handling

The script includes comprehensive error handling:
- Continues processing even if individual files fail
- Logs all errors for debugging
- Rolls back database changes if table creation fails
- Creates missing directories automatically

## Example Output

```
2024-01-15 10:30:00 - INFO - Starting CSV to SQLite conversion for: /path/to/data
2024-01-15 10:30:00 - INFO - Found 1 expiry folders
2024-01-15 10:30:00 - INFO - Processing expiry folder: 07 Aug Exp
2024-01-15 10:30:00 - INFO - Processing day folder: 06 Aug
2024-01-15 10:30:00 - INFO - Creating database: 07 Aug Exp/06 Aug/07_Aug_Exp_06_Aug.db
2024-01-15 10:30:01 - INFO - Processing 5S folder: 07 Aug Exp/06 Aug/5S
2024-01-15 10:30:01 - INFO - Processing CSV file: 07 Aug Exp/06 Aug/5S/nse_nifty50_index_min.csv
2024-01-15 10:30:02 - INFO - Created table: five_sec_nse_nifty50_index_min
2024-01-15 10:30:02 - INFO - Successfully imported 4502 rows into table five_sec_nse_nifty50_index_min
...
2024-01-15 10:30:15 - INFO - CSV to SQLite conversion completed!
``` 