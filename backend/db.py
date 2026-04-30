import mysql.connector
from mysql.connector import Error, pooling
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Database:
    _instance = None
    _connection_pool = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
            cls._initialize_pool()
        return cls._instance

    @classmethod
    def _initialize_pool(cls):
        try:
            cls._connection_pool = pooling.MySQLConnectionPool(
                pool_name="mypool",
                pool_size=5,
                host=os.getenv('DB_HOST', 'localhost'),
                user=os.getenv('DB_USER', 'root'),
                password=os.getenv('DB_PASSWORD', ''),
                database=os.getenv('DB_NAME', 'flight_booking')
            )
            print("Successfully created connection pool")
        except Error as e:
            print(f"Error creating connection pool: {e}")
            raise

    def get_connection(self):
        return self._connection_pool.get_connection()

def init_db():
    """Initialize the database with required tables"""
    try:
        # Create database if not exists
        connection = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', '')
        )
        cursor = connection.cursor()
        
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {os.getenv('DB_NAME', 'flight_booking')}")
        cursor.close()
        connection.close()
        
        # Now connect to the specific database
        db = Database()
        connection = db.get_connection()
        cursor = connection.cursor()
        
        # Create users table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            full_name VARCHAR(100),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
        """)
        
        # Create bookings table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            flight_number VARCHAR(20) NOT NULL,
            departure_airport VARCHAR(10) NOT NULL,
            arrival_airport VARCHAR(10) NOT NULL,
            departure_time DATETIME NOT NULL,
            arrival_time DATETIME NOT NULL,
            booking_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            airline VARCHAR(50),
            price DECIMAL(10, 2),
            booking_reference VARCHAR(20) UNIQUE,
            status VARCHAR(20) DEFAULT 'confirmed',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """)
        
        # Create user_sessions table for JWT token storage
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_sessions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            token VARCHAR(500) NOT NULL,
            expires_at TIMESTAMP NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """)
        
        connection.commit()
        print("Database and tables created successfully!")
        
    except Error as e:
        print(f"Error initializing database: {e}")
        raise
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

def add_booking_reference_column():
    """Add booking_reference column to bookings table if it doesn't exist"""
    try:
        db = Database()
        connection = db.get_connection()
        cursor = connection.cursor()
        
        # Check if column exists
        cursor.execute("SHOW COLUMNS FROM bookings LIKE 'booking_reference'")
        if not cursor.fetchone():
            # Add the column if it doesn't exist
            cursor.execute("""
                ALTER TABLE bookings 
                ADD COLUMN booking_reference VARCHAR(20) UNIQUE
            """)
            connection.commit()
            print("Added booking_reference column to bookings table")
        
    except Error as e:
        print(f"Error adding booking_reference column: {e}")
        raise
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

def check_database():
    """Check database connection and table structure"""
    try:
        db = Database()
        connection = db.get_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Check if bookings table exists
        cursor.execute("SHOW TABLES LIKE 'bookings'")
        if not cursor.fetchone():
            print("Bookings table does not exist!")
            return False
            
        # Check bookings table structure
        cursor.execute("DESCRIBE bookings")
        columns = cursor.fetchall()
        print("Bookings table columns:")
        for column in columns:
            print(f"- {column['Field']}: {column['Type']}")
            
        return True
        
    except Exception as e:
        print(f"Error checking database: {e}")
        return False
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'connection' in locals():
            connection.close()

# Initialize database when this module is imported
init_db()
add_booking_reference_column()
check_database()
