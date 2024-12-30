import sqlite3
import pandas as pd
from pathlib import Path

def verify_database(db_path):
    """
    Verify the database structure and show sample data
    
    Args:
        db_path (str): Path to the SQLite database
    """
    try:
        # Connect to the database
        conn = sqlite3.connect(db_path)
        
        print(f"Database: {db_path}")
        print("=" * 50)
        
        # Get all table names
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        print(f"Total tables found: {len(tables)}")
        print("\nTables:")
        print("-" * 30)
        
        for table in tables:
            table_name = table[0]
            print(f"\nTable: {table_name}")
            
            # Get table schema
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            
            print("Columns:")
            for col in columns:
                col_id, col_name, col_type, not_null, default_val, pk = col
                print(f"  - {col_name} ({col_type})")
            
            # Get row count
            cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
            row_count = cursor.fetchone()[0]
            print(f"Row count: {row_count:,}")
            
            # Show sample data (first 3 rows)
            if row_count > 0:
                df = pd.read_sql_query(f"SELECT * FROM {table_name} LIMIT 3", conn)
                print("Sample data:")
                print(df.to_string(index=False))
            
            print("-" * 30)
        
        conn.close()
        
    except Exception as e:
        print(f"Error verifying database: {e}")

def query_sample_data(db_path, table_name, limit=5):
    """
    Query sample data from a specific table
    
    Args:
        db_path (str): Path to the SQLite database
        table_name (str): Name of the table to query
        limit (int): Number of rows to return
    """
    try:
        conn = sqlite3.connect(db_path)
        
        # Query sample data
        query = f"SELECT * FROM {table_name} LIMIT {limit}"
        df = pd.read_sql_query(query, conn)
        
        print(f"\nSample data from {table_name}:")
        print("=" * 50)
        print(df.to_string(index=False))
        
        conn.close()
        
    except Exception as e:
        print(f"Error querying data: {e}")

def main():
    """
    Main function to verify the database
    """
    # Find the database file
    db_path = Path("07 Aug Exp/06 Aug/07 Aug Exp_06_Aug.db")
    
    if db_path.exists():
        print("Database verification completed successfully!")
        print("\n" + "="*60)
        
        # Verify database structure
        verify_database(str(db_path))
        
        # Show sample queries
        print("\n" + "="*60)
        print("SAMPLE QUERIES")
        print("="*60)
        
        # Example 1: Get Nifty 50 index data
        print("\n1. Nifty 50 Index Data (5S):")
        query_sample_data(str(db_path), "five_sec_nse_nifty50_index_min", 3)
        
        # Example 2: Get option data
        print("\n2. Nifty 24400 CE Option Data (5S):")
        query_sample_data(str(db_path), "five_sec_nse_nifty2580724400ce_min", 3)
        
        # Example 3: Get stock data
        print("\n3. ADANIENT Stock Data:")
        query_sample_data(str(db_path), "stks_adanient_eq", 3)
        
        # Example 4: Get tick data
        print("\n4. 24400 CE Tick Data:")
        query_sample_data(str(db_path), "tick_fno_24400ce", 3)
        
    else:
        print(f"Database not found at: {db_path}")
        print("Please run the csv_to_sqlite_converter.py script first.")

if __name__ == "__main__":
    main() 