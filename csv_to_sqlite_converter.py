import os
import sqlite3
import pandas as pd
from pathlib import Path
import logging
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class CSVToSQLiteConverter:
    def __init__(self, base_path):
        """
        Initialize the converter with the base path containing expiry folders
        
        Args:
            base_path (str): Path to the directory containing expiry folders
        """
        self.base_path = Path(base_path)
        
    def create_database(self, db_path):
        """
        Create a new SQLite database
        
        Args:
            db_path (str): Path to the database file
            
        Returns:
            sqlite3.Connection: Database connection
        """
        try:
            # Ensure the directory exists
            os.makedirs(os.path.dirname(db_path), exist_ok=True)
            
            # Create database connection
            conn = sqlite3.connect(db_path)
            logger.info(f"Created database: {db_path}")
            return conn
        except Exception as e:
            logger.error(f"Error creating database {db_path}: {e}")
            raise
    
    def create_table_schema(self, conn, table_name, df):
        """
        Create table schema based on DataFrame structure
        
        Args:
            conn (sqlite3.Connection): Database connection
            table_name (str): Name of the table
            df (pandas.DataFrame): DataFrame to infer schema from
        """
        try:
            # Convert DataFrame to SQL and create table
            df.to_sql(table_name, conn, if_exists='replace', index=False)
            logger.info(f"Created table: {table_name}")
        except Exception as e:
            logger.error(f"Error creating table {table_name}: {e}")
            raise
    
    def process_csv_file(self, csv_path, conn, table_name):
        """
        Process a single CSV file and import data into SQLite table
        
        Args:
            csv_path (str): Path to the CSV file
            conn (sqlite3.Connection): Database connection
            table_name (str): Name of the table to create
        """
        try:
            logger.info(f"Processing CSV file: {csv_path}")
            
            # Read CSV file
            df = pd.read_csv(csv_path)
            
            # Clean column names (remove special characters and spaces)
            df.columns = [col.strip().replace(' ', '_').replace('-', '_') for col in df.columns]
            
            # Convert timestamp columns to proper format if they exist
            timestamp_columns = ['timestamp', 'date']
            for col in timestamp_columns:
                if col in df.columns:
                    try:
                        # Try to parse as datetime
                        df[col] = pd.to_datetime(df[col])
                    except:
                        # If parsing fails, keep as string
                        pass
            
            # Create table and import data
            self.create_table_schema(conn, table_name, df)
            
            logger.info(f"Successfully imported {len(df)} rows into table {table_name}")
            
        except Exception as e:
            logger.error(f"Error processing CSV file {csv_path}: {e}")
            raise
    
    def get_table_name(self, csv_file, data_type):
        """
        Generate table name based on CSV file and data type
        
        Args:
            csv_file (str): CSV filename
            data_type (str): Type of data (5S, min_fno, stks, tick_fno)
            
        Returns:
            str: Table name
        """
        # Remove file extension and clean the name
        base_name = os.path.splitext(csv_file)[0]
        
        # Clean the name for SQL table
        table_name = base_name.replace('-', '_').replace(' ', '_').lower()
        
        # Handle special case for 5S data type (SQLite doesn't like table names starting with numbers)
        if data_type == '5S':
            data_type_prefix = 'five_sec'
        else:
            data_type_prefix = data_type.lower()
        
        # Add data type prefix for organization
        return f"{data_type_prefix}_{table_name}"
    
    def process_day_folder(self, day_path, expiry_name):
        """
        Process all CSV files in a day folder and create SQLite database
        
        Args:
            day_path (Path): Path to the day folder
            expiry_name (str): Name of the expiry folder
        """
        day_name = day_path.name
        db_name = f"{expiry_name}_{day_name.replace(' ', '_')}.db"
        db_path = day_path / db_name
        
        logger.info(f"Processing day folder: {day_path}")
        logger.info(f"Creating database: {db_path}")
        
        # Create database connection
        conn = self.create_database(str(db_path))
        
        try:
            # Process each data type folder
            data_types = ['5S', 'min_fno', 'stks', 'tick_fno']
            
            for data_type in data_types:
                data_type_path = day_path / data_type
                
                if data_type_path.exists() and data_type_path.is_dir():
                    logger.info(f"Processing {data_type} folder: {data_type_path}")
                    
                    # Process all CSV files in the data type folder
                    for csv_file in data_type_path.glob("*.csv"):
                        if csv_file.is_file():
                            table_name = self.get_table_name(csv_file.name, data_type)
                            self.process_csv_file(str(csv_file), conn, table_name)
                else:
                    logger.warning(f"Data type folder not found: {data_type_path}")
            
            # Commit all changes
            conn.commit()
            logger.info(f"Successfully created database: {db_path}")
            
        except Exception as e:
            logger.error(f"Error processing day folder {day_path}: {e}")
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def process_expiry_folder(self, expiry_path):
        """
        Process all day folders in an expiry folder
        
        Args:
            expiry_path (Path): Path to the expiry folder
        """
        expiry_name = expiry_path.name
        logger.info(f"Processing expiry folder: {expiry_path}")
        
        # Find all day folders (folders that contain date-like names)
        day_folders = [f for f in expiry_path.iterdir() if f.is_dir()]
        
        for day_folder in day_folders:
            try:
                self.process_day_folder(day_folder, expiry_name)
            except Exception as e:
                logger.error(f"Error processing day folder {day_folder}: {e}")
                continue
    
    def convert_all(self):
        """
        Convert all CSV files in all expiry folders to SQLite databases
        """
        logger.info(f"Starting CSV to SQLite conversion for: {self.base_path}")
        
        # Find all expiry folders
        expiry_folders = [f for f in self.base_path.iterdir() if f.is_dir() and 'Exp' in f.name]
        
        if not expiry_folders:
            logger.warning(f"No expiry folders found in {self.base_path}")
            return
        
        logger.info(f"Found {len(expiry_folders)} expiry folders")
        
        for expiry_folder in expiry_folders:
            try:
                self.process_expiry_folder(expiry_folder)
            except Exception as e:
                logger.error(f"Error processing expiry folder {expiry_folder}: {e}")
                continue
        
        logger.info("CSV to SQLite conversion completed!")

def main():
    """
    Main function to run the CSV to SQLite converter
    """
    # Get the current working directory
    current_dir = os.getcwd()
    
    # Create converter instance
    converter = CSVToSQLiteConverter(current_dir)
    
    # Convert all CSV files
    converter.convert_all()

if __name__ == "__main__":
    main() 