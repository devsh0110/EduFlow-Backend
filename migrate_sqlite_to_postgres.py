"""
SQLite to PostgreSQL Migration Script
This script migrates data from an existing SQLite database to PostgreSQL.
Run this after setting up PostgreSQL and before running the seed script.
"""

import sys
import os
import sqlite3
from datetime import date, datetime

# Add parent directory to path
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from sqlalchemy import create_engine, text
from app.core.config import settings

def migrate_sqlite_to_postgres():
    sqlite_db_path = "eduflow.db"
    
    # Check if SQLite database exists
    if not os.path.exists(sqlite_db_path):
        print(f"SQLite database '{sqlite_db_path}' not found. No migration needed.")
        print("If you want to seed fresh data, run: python seed_data.py")
        return
    
    print(f"Found SQLite database: {sqlite_db_path}")
    print("Starting migration to PostgreSQL...")
    
    # Connect to SQLite
    sqlite_conn = sqlite3.connect(sqlite_db_path)
    sqlite_conn.row_factory = sqlite3.Row
    sqlite_cursor = sqlite_conn.cursor()
    
    # Connect to PostgreSQL
    pg_engine = create_engine(settings.DATABASE_URL)
    pg_conn = pg_engine.connect()
    
    try:
        # Get all table names from SQLite
        sqlite_cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in sqlite_cursor.fetchall()]
        
        print(f"Found {len(tables)} tables to migrate: {tables}")
        
        # Migrate each table
        for table in tables:
            print(f"Migrating table: {table}")
            
            # Get all data from SQLite
            sqlite_cursor.execute(f"SELECT * FROM {table}")
            rows = sqlite_cursor.fetchall()
            
            if not rows:
                print(f"  No data in {table}, skipping...")
                continue
            
            # Get column names
            columns = [description[0] for description in sqlite_cursor.description]
            
            # Insert into PostgreSQL
            for row in rows:
                row_dict = dict(zip(columns, row))
                
                # Handle datetime/date conversions if needed
                for key, value in row_dict.items():
                    if isinstance(value, str):
                        # Try to parse date/datetime strings
                        try:
                            if 'T' in value:
                                row_dict[key] = datetime.fromisoformat(value)
                            else:
                                row_dict[key] = date.fromisoformat(value)
                        except:
                            pass
                
                # Build INSERT statement
                placeholders = ', '.join([f':{col}' for col in columns])
                insert_stmt = text(f"""
                    INSERT INTO {table} ({', '.join(columns)}) 
                    VALUES ({placeholders})
                    ON CONFLICT DO NOTHING
                """)
                
                pg_conn.execute(insert_stmt, row_dict)
            
            pg_conn.commit()
            print(f"  Migrated {len(rows)} rows from {table}")
        
        print("\nMigration completed successfully!")
        print("You can now safely delete the SQLite database file if desired.")
        
    except Exception as e:
        pg_conn.rollback()
        print(f"Error during migration: {e}")
        raise e
    finally:
        sqlite_conn.close()
        pg_conn.close()

if __name__ == "__main__":
    migrate_sqlite_to_postgres()
