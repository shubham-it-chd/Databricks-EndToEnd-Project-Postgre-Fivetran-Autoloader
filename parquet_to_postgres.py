import pandas as pd
import os
import re
from pathlib import Path

def clean_column_name(col_name):
    """Clean column name for PostgreSQL compatibility"""
    # Remove special characters and replace with underscore
    cleaned = re.sub(r'[^a-zA-Z0-9_]', '_', str(col_name))
    # Remove leading numbers
    cleaned = re.sub(r'^[0-9]+', '', cleaned)
    # Remove multiple underscores
    cleaned = re.sub(r'_+', '_', cleaned)
    # Remove leading/trailing underscores
    cleaned = cleaned.strip('_')
    # Ensure it's not empty
    if not cleaned:
        cleaned = 'column_' + str(hash(col_name) % 10000)
    return cleaned.lower()

def get_postgres_type(dtype):
    """Convert pandas dtype to PostgreSQL type"""
    if 'int' in str(dtype):
        if '64' in str(dtype):
            return 'BIGINT'
        elif '32' in str(dtype):
            return 'INTEGER'
        else:
            return 'INTEGER'
    elif 'float' in str(dtype):
        if '64' in str(dtype):
            return 'DOUBLE PRECISION'
        else:
            return 'REAL'
    elif 'bool' in str(dtype):
        return 'BOOLEAN'
    elif 'datetime' in str(dtype):
        return 'TIMESTAMP'
    else:
        return 'TEXT'

def escape_sql_value(value):
    """Escape SQL values properly"""
    if value is None or pd.isna(value):
        return 'NULL'
    elif isinstance(value, (int, float)):
        return str(value)
    elif isinstance(value, bool):
        return 'TRUE' if value else 'FALSE'
    else:
        # Escape single quotes and convert to string
        escaped_value = str(value).replace("'", "''")
        return f"'{escaped_value}'"

def parquet_to_postgres_sql(parquet_file):
    """Convert a parquet file to PostgreSQL SQL script"""
    print(f"Processing {parquet_file}...")
    
    # Read parquet file
    df = pd.read_parquet(parquet_file)
    
    # Get table name from file name
    table_name = Path(parquet_file).stem.lower()
    table_name = re.sub(r'[^a-zA-Z0-9_]', '_', table_name)
    table_name = re.sub(r'_+', '_', table_name).strip('_')
    
    # Clean column names
    df.columns = [clean_column_name(col) for col in df.columns]
    
    # Generate CREATE TABLE statement
    create_table_sql = f"CREATE TABLE IF NOT EXISTS {table_name} (\n"
    columns = []
    for col_name, dtype in df.dtypes.items():
        pg_type = get_postgres_type(dtype)
        columns.append(f"    {col_name} {pg_type}")
    
    create_table_sql += ",\n".join(columns)
    create_table_sql += "\n);\n\n"
    
    # Generate INSERT statements
    insert_sql = ""
    if len(df) > 0:
        # Insert in batches of 1000 rows
        batch_size = 1000
        for i in range(0, len(df), batch_size):
            batch = df.iloc[i:i+batch_size]
            
            # Get column names
            column_names = ", ".join(batch.columns)
            
            # Generate values
            values_list = []
            for _, row in batch.iterrows():
                row_values = [escape_sql_value(val) for val in row]
                values_list.append(f"({', '.join(row_values)})")
            
            insert_sql += f"INSERT INTO {table_name} ({column_names}) VALUES\n"
            insert_sql += ",\n".join(values_list)
            insert_sql += ";\n\n"
    
    return create_table_sql + insert_sql

def main():
    """Convert all parquet files to PostgreSQL SQL scripts"""
    # Find all parquet files
    parquet_files = [f for f in os.listdir('.') if f.endswith('.parquet')]
    
    if not parquet_files:
        print("No parquet files found in current directory")
        return
    
    print(f"Found {len(parquet_files)} parquet files:")
    for file in parquet_files:
        print(f"  - {file}")
    
    # Convert each parquet file
    for parquet_file in parquet_files:
        try:
            sql_content = parquet_to_postgres_sql(parquet_file)
            
            # Write to SQL file
            sql_filename = f"{Path(parquet_file).stem}.sql"
            with open(sql_filename, 'w', encoding='utf-8') as f:
                f.write(f"-- PostgreSQL SQL script generated from {parquet_file}\n")
                f.write(f"-- Generated on: {pd.Timestamp.now()}\n\n")
                f.write(sql_content)
            
            print(f"✓ Created {sql_filename}")
            
        except Exception as e:
            print(f"✗ Error processing {parquet_file}: {str(e)}")
    
    # Create a combined SQL file
    print("\nCreating combined SQL file...")
    combined_sql = "-- Combined PostgreSQL SQL script for all parquet files\n"
    combined_sql += f"-- Generated on: {pd.Timestamp.now()}\n\n"
    
    for parquet_file in parquet_files:
        try:
            sql_content = parquet_to_postgres_sql(parquet_file)
            combined_sql += f"-- ==========================================\n"
            combined_sql += f"-- Table: {Path(parquet_file).stem}\n"
            combined_sql += f"-- Source: {parquet_file}\n"
            combined_sql += f"-- ==========================================\n\n"
            combined_sql += sql_content
            combined_sql += "\n"
        except Exception as e:
            combined_sql += f"-- Error processing {parquet_file}: {str(e)}\n\n"
    
    with open('all_tables.sql', 'w', encoding='utf-8') as f:
        f.write(combined_sql)
    
    print("✓ Created all_tables.sql (combined script)")

if __name__ == "__main__":
    main() 