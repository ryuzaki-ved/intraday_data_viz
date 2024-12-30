import sqlite3
import pandas as pd
from pathlib import Path

def get_database_summary(db_path):
    """
    Get a comprehensive summary of the database
    
    Args:
        db_path (str): Path to the SQLite database
    """
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("=" * 80)
        print("DATABASE SUMMARY")
        print("=" * 80)
        print(f"Database: {db_path}")
        print(f"Size: {Path(db_path).stat().st_size / (1024*1024):.2f} MB")
        print()
        
        # Get all table names
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
        tables = cursor.fetchall()
        
        print(f"Total Tables: {len(tables)}")
        print()
        
        # Group tables by data type
        table_groups = {
            '5-Second Data': [],
            'Minute F&O Data': [],
            'Stock Data': [],
            'Tick F&O Data': []
        }
        
        for table in tables:
            table_name = table[0]
            if table_name.startswith('five_sec_'):
                table_groups['5-Second Data'].append(table_name)
            elif table_name.startswith('min_fno_'):
                table_groups['Minute F&O Data'].append(table_name)
            elif table_name.startswith('stks_'):
                table_groups['Stock Data'].append(table_name)
            elif table_name.startswith('tick_fno_'):
                table_groups['Tick F&O Data'].append(table_name)
        
        total_rows = 0
        
        for group_name, group_tables in table_groups.items():
            if group_tables:
                print(f"{group_name} ({len(group_tables)} tables):")
                print("-" * 60)
                
                for table_name in group_tables:
                    # Get row count
                    cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
                    row_count = cursor.fetchone()[0]
                    total_rows += row_count
                    
                    # Get table schema
                    cursor.execute(f"PRAGMA table_info({table_name});")
                    columns = cursor.fetchall()
                    
                    print(f"  {table_name}")
                    print(f"    Rows: {row_count:,}")
                    print(f"    Columns: {len(columns)}")
                    print(f"    Schema: {', '.join([col[1] for col in columns])}")
                    print()
        
        print("=" * 80)
        print(f"TOTAL ROWS ACROSS ALL TABLES: {total_rows:,}")
        print("=" * 80)
        
        conn.close()
        
    except Exception as e:
        print(f"Error getting database summary: {e}")

def show_sample_queries(db_path):
    """
    Show example queries for different data types
    
    Args:
        db_path (str): Path to the SQLite database
    """
    try:
        conn = sqlite3.connect(db_path)
        
        print("\n" + "=" * 80)
        print("EXAMPLE QUERIES")
        print("=" * 80)
        
        # Example 1: Get Nifty 50 data for a specific time range
        print("\n1. Nifty 50 Index Data (5-second intervals) - First 5 records:")
        query1 = """
        SELECT timestamp, open, high, low, close, volume 
        FROM five_sec_nse_nifty50_index_min 
        ORDER BY timestamp 
        LIMIT 5;
        """
        df1 = pd.read_sql_query(query1, conn)
        print(df1.to_string(index=False))
        
        # Example 2: Get option data with high volume
        print("\n2. Nifty 24400 CE Option Data - High Volume Records:")
        query2 = """
        SELECT timestamp, open, high, low, close, volume, oi 
        FROM five_sec_nse_nifty2580724400ce_min 
        WHERE volume > 10000 
        ORDER BY volume DESC 
        LIMIT 5;
        """
        df2 = pd.read_sql_query(query2, conn)
        print(df2.to_string(index=False))
        
        # Example 3: Get stock data with cumulative turnover
        print("\n3. ADANIENT Stock Data - High Turnover Records:")
        query3 = """
        SELECT date, price, qty, trnvr, cum_trnvr 
        FROM stks_adanient_eq 
        WHERE trnvr > 1000000 
        ORDER BY trnvr DESC 
        LIMIT 5;
        """
        df3 = pd.read_sql_query(query3, conn)
        print(df3.to_string(index=False))
        
        # Example 4: Get tick data for a specific time
        print("\n4. 24400 CE Tick Data - 9:15 AM Records:")
        query4 = """
        SELECT date, price, qty, trnvr, cum_trnvr 
        FROM tick_fno_24400ce 
        WHERE date LIKE '%09:15%' 
        ORDER BY date 
        LIMIT 5;
        """
        df4 = pd.read_sql_query(query4, conn)
        print(df4.to_string(index=False))
        
        # Example 5: Summary statistics
        print("\n5. Summary Statistics - Nifty 50 Index:")
        query5 = """
        SELECT 
            MIN(open) as min_open,
            MAX(high) as max_high,
            MIN(low) as min_low,
            MAX(close) as max_close,
            SUM(volume) as total_volume,
            COUNT(*) as total_records
        FROM five_sec_nse_nifty50_index_min;
        """
        df5 = pd.read_sql_query(query5, conn)
        print(df5.to_string(index=False))
        
        conn.close()
        
    except Exception as e:
        print(f"Error showing sample queries: {e}")

def main():
    """
    Main function to show database summary and examples
    """
    db_path = Path("07 Aug Exp/06 Aug/07 Aug Exp_06_Aug.db")
    
    if db_path.exists():
        # Show database summary
        get_database_summary(str(db_path))
        
        # Show example queries
        show_sample_queries(str(db_path))
        
        print("\n" + "=" * 80)
        print("USAGE NOTES")
        print("=" * 80)
        print("1. The database contains intraday market data for 06 Aug 2025")
        print("2. Data is organized by time intervals: 5-second, minute, and tick-level")
        print("3. Each table is prefixed with its data type for easy identification")
        print("4. Timestamp columns are properly formatted for time-based queries")
        print("5. Use standard SQL queries to analyze the data")
        print("\nExample: SELECT * FROM five_sec_nse_nifty50_index_min WHERE timestamp > '2025-08-06 10:00:00';")
        
    else:
        print(f"Database not found at: {db_path}")
        print("Please run the csv_to_sqlite_converter.py script first.")

if __name__ == "__main__":
    main() 