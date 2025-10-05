#!/usr/bin/env python3
"""
Database initialization script for the Property_Abacus App
Creates and populates the SQLite database with property data
"""

import sqlite3
import os

def create_database():
    """Create the  property data database and populate it with data"""
    
    # Database file path
    db_path = "property.db"

    # Remove existing database if it exists
    if os.path.exists(db_path):
        os.remove(db_path)
        print("Removed existing database")
    
    # Connect to database (creates new file)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create Refurbish_Cost table
    cursor.execute('''
        CREATE TABLE Refurbish_Cost 
        (
            ID INTEGER PRIMARY KEY AUTOINCREMENT
            ,Item TEXT NOT NULL
            ,Price_unit REAL NOT NULL 
        )
    ''')
    
    # Refurbish cost data to insert 
    Refurbish_data = [
        ("Kitchen", 4000.00),
        ("Toilets", 2000.00),
        ("Carpet / Flooring per room", 1000.00),
        ("Central Heating", 2000.00),
        ("Garden", 1300.00),
        ("Windows", 300.00),
        ("Painting per room", 1000.00),
        ("Re-wiring", 4000.00),
        ("Roofing", 7000.00),
        ("Contingency", 500.0)
    ]

    # Insert refurbish cost data
    cursor.executemany('''
        INSERT INTO Refurbish_Cost (Item, Price_unit)
        VALUES (?, ?)
    ''', Refurbish_data)
    
    # Create Operational_Cost table
    cursor.execute('''
        CREATE TABLE Operational_Cost 
        (
            ID INTEGER PRIMARY KEY AUTOINCREMENT
            ,Item TEXT NOT NULL
            ,Cost_Percent REAL NOT NULL
        )
    ''')
    # Operational cost data to insert
    Operational_data = [
        ("Solicitor", 2000.00),
        ("Broker", 550.00),
        ("Finance_interest", 5.00),
        ("Stamp_duty", 3.00),
        ("Reprice_Rate", 2.00),
        ("Management", 10.00),
        ("Maintenance", 10.00),
    ]

    # Insert operational cost data
    cursor.executemany('''
        INSERT INTO Operational_Cost (Item, Cost_Percent)
        VALUES (?, ?)
    ''', Operational_data)

    # Commit changes and close connection
    conn.commit()
    conn.close()
    
    print(f"Database '{db_path}' created successfully!")
    print(f"Inserted {len(Refurbish_data)} refurbish cost items.")
    print(f"Inserted {len(Operational_data)} operational cost items.")

def verify_database():
    """Verify the database was created correctly"""
    conn = sqlite3.connect("property.db")
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM Refurbish_Cost")
    count = cursor.fetchone()[0]
    print(f"Database contains {count} refurbish cost items.")
    
    # Show a sample record
    cursor.execute("SELECT * FROM Refurbish_Cost LIMIT 3")
    sample_items = cursor.fetchall()
    print("\nSample refurbish cost items:")
    for item in sample_items:
        print(f"  {item[1]} {item[2]}")

    conn.close()

    # Verify operational cost data
    conn = sqlite3.connect("property.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM Operational_Cost")
    count = cursor.fetchone()[0]
    print(f"Database contains {count} operational cost items.")

    # Show a sample record
    cursor.execute("SELECT * FROM Operational_Cost LIMIT 3")
    sample_items = cursor.fetchall()
    print("\nSample operational cost items:")
    for item in sample_items:
        print(f"  {item[1]}% {item[2]}")

if __name__ == "__main__":
    print("Creating property database...")
    create_database()
    verify_database()
    print("\nDatabase initialization complete!")
    print()
    