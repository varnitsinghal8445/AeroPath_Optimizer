import os
from db import Database
from datetime import datetime

def add_booking_date_column():
    """Add booking_date column to bookings table if it doesn't exist"""
    db = Database()
    conn = None
    cursor = None
    
    try:
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Check if booking_date column exists
        cursor.execute("""
            SELECT COUNT(*) 
            FROM information_schema.COLUMNS 
            WHERE TABLE_SCHEMA = DATABASE() 
            AND TABLE_NAME = 'bookings' 
            AND COLUMN_NAME = 'booking_date'
        """)
        
        column_exists = cursor.fetchone()[0] > 0
        
        if not column_exists:
            print("Adding booking_date column to bookings table...")
            cursor.execute("""
                ALTER TABLE bookings 
                ADD COLUMN booking_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
                AFTER arrival_time
            """)
            conn.commit()
            print("Successfully added booking_date column")
        else:
            print("booking_date column already exists")
            
    except Exception as e:
        print(f"Error adding booking_date column: {e}")
        if conn:
            conn.rollback()
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

if __name__ == "__main__":
    add_booking_date_column()
