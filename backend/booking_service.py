from db import Database
from datetime import datetime, date
import time
import random
import heapq

db = Database()

class BookingService:
    def __init__(self, db):
        self.db = db

    def _generate_booking_reference(self) -> str:
        """Generate a unique booking reference"""
        return f"BK{int(time.time())}{random.randint(1000, 9999)}"

    def create_booking(self, user_id: int, booking_data: dict) -> dict:
        """
        Create a new booking for a user.
        
        Args:
            user_id (int): ID of the user making the booking
            booking_data (dict): Dictionary containing booking details
            
        Returns:
            dict: Dictionary containing the booking details or error message
        """
        print(f"create_booking called with user_id: {user_id} and data: {booking_data}")
        
        # Validate required fields
        required_fields = ['flight_number', 'departure_airport', 'arrival_airport', 
                         'departure_time', 'arrival_time']
        
        missing_fields = [field for field in required_fields if field not in booking_data]
        if missing_fields:
            error_msg = f"Missing required fields: {', '.join(missing_fields)}"
            print(error_msg)
            return {"error": error_msg, "status": 400}
        
        try:
            # Parse date strings to datetime objects
            departure_time = datetime.fromisoformat(booking_data['departure_time'].replace('Z', '+00:00'))
            arrival_time = datetime.fromisoformat(booking_data['arrival_time'].replace('Z', '+00:00'))
        except (ValueError, TypeError) as e:
            error_msg = f"Invalid date format: {str(e)}"
            print(error_msg)
            return {"error": error_msg, "status": 400}
        
        conn = None
        cursor = None
        try:
            conn = db.get_connection()
            cursor = conn.cursor(dictionary=True)
            
            # Parse booking date if provided, otherwise use current time
            booking_date = datetime.fromisoformat(booking_data.get('booking_date', datetime.utcnow().isoformat()))
            
            # Insert the booking
            query = """
                INSERT INTO bookings (
                    user_id, flight_number, departure_airport, arrival_airport,
                    departure_time, arrival_time, airline, price, status, booking_date
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            values = (
                user_id,
                booking_data['flight_number'],
                booking_data['departure_airport'],
                booking_data['arrival_airport'],
                departure_time,
                arrival_time,
                booking_data.get('airline', ''),
                float(booking_data.get('price', 0)),
                booking_data.get('status', 'confirmed'),
                booking_date
            )
            
            print(f"Executing query: {query} with values: {values}")
            cursor.execute(query, values)
            booking_id = cursor.lastrowid
            conn.commit()
            
            # Get the created booking with all fields
            cursor.execute("""
                SELECT 
                    id,
                    user_id,
                    flight_number,
                    departure_airport,
                    arrival_airport,
                    departure_time,
                    arrival_time,
                    airline,
                    price,
                    status,
                    created_at,
                    updated_at,
                    CONCAT('BOOK-', id) as booking_reference
                FROM bookings 
                WHERE id = %s
            """, (booking_id,))
            
            booking = cursor.fetchone()
            
            # Convert datetime objects to ISO format strings
            if booking:
                for field in ['created_at', 'updated_at', 'departure_time', 'arrival_time']:
                    if field in booking and booking[field]:
                        booking[field] = booking[field].isoformat() + 'Z'
            
            print(f"Created booking: {booking}")
            return booking
        
        except Exception as e:
            print(f"Error creating booking: {str(e)}")
            return {"error": str(e)}
        finally:
            if 'cursor' in locals():
                cursor.close()
            if 'conn' in locals():
                conn.close()
    

    # Dijkstra's Algorithm for finding best route
    def find_shortest_path(graph, start, end, weight='cost'):
    # Priority queue: (total_cost, current_city, path)
        heap = [(0, start, [start])]
        visited = set()
        
        while heap:
            total_cost, current, path = heapq.heappop(heap)
            
            if current == end:
                return {
                    'path': path,
                    'total_cost': total_cost,
                    'stops': len(path) - 2
                }
                
            if current in visited:
                continue
                
            visited.add(current)
            
            for neighbor, cost in graph.get(current, {}).items():
                if neighbor not in visited:
                    heapq.heappush(heap, (total_cost + cost, neighbor, path + [neighbor]))
        
        return None

    def get_user_bookings(self, user_id):
        """
        Get all bookings for a specific user with simplified data structure.
        """
        print(f"\n=== Starting get_user_bookings for user_id: {user_id} ===")
        conn = None
        cursor = None
        
        try:
            # Ensure user_id is an integer
            user_id = int(user_id)
            print(f"Converted user_id to int: {user_id}")
            
            # Get database connection
            conn = db.get_connection()
            if not conn or not conn.is_connected():
                raise Exception("Failed to connect to database")
                
            cursor = conn.cursor(dictionary=True)
            
            # Simplified query that just gets the basic booking info
            query = """
                SELECT 
                    id,
                    user_id,
                    flight_number,
                    departure_airport,
                    arrival_airport,
                    departure_time,
                    arrival_time,
                    airline,
                    price,
                    status,
                    created_at,
                    updated_at,
                    CONCAT('BOOK-', id) as booking_reference
                FROM bookings 
                WHERE user_id = %s 
                ORDER BY created_at DESC
            """
            
            print(f"Executing query with user_id: {user_id}")
            cursor.execute(query, (user_id,))
            
            # Convert all rows to a list of dictionaries
            bookings = []
            for row in cursor.fetchall():
                # Convert datetime objects to ISO format strings
                booking = {}
                for key, value in row.items():
                    if isinstance(value, (datetime, date)):
                        booking[key] = value.isoformat() + 'Z'
                    else:
                        booking[key] = value
                bookings.append(booking)
            
            print(f"Found {len(bookings)} bookings for user {user_id}")
            return bookings
            
        except ValueError as ve:
            error_msg = f"Invalid user ID format: {str(ve)}"
            print(f"ERROR: {error_msg}")
            return {"error": "Invalid user ID format", "status": 400}
            
        except Exception as e:
            error_msg = f"Error in get_user_bookings: {str(e)}"
            print(f"ERROR: {error_msg}")
            import traceback
            traceback.print_exc()
            return {"error": "Failed to retrieve bookings", "details": str(e), "status": 500}
            
        finally:
            try:
                if cursor:
                    cursor.close()
                if conn and conn.is_connected():
                    conn.close()
            except Exception as close_error:
                print(f"Error closing database connection: {close_error}")
    
    @staticmethod
    def get_booking_by_id(booking_id, user_id=None):
        """
        Get a specific booking by ID
        
        Args:
            booking_id (int): ID of the booking
            user_id (int, optional): If provided, verifies the booking belongs to this user
            
        Returns:
            dict: Booking details or None if not found
        """
        connection = db.get_connection()
        cursor = connection.cursor(dictionary=True)
        
        try:
            query = """
                SELECT b.*, 
                       DATE_FORMAT(b.departure_time, '%%Y-%%m-%%dT%%H:%%i:%%sZ') as departure_time,
                       DATE_FORMAT(b.arrival_time, '%%Y-%%m-%%dT%%H:%%i:%%sZ') as arrival_time,
                       u.username, u.email
                FROM bookings b
                JOIN users u ON b.user_id = u.id
                WHERE b.id = %s
            """
            
            params = [booking_id]
            
            if user_id is not None:
                query += " AND b.user_id = %s"
                params.append(user_id)
                
            cursor.execute(query, tuple(params))
            booking = cursor.fetchone()
            
            return booking
            
        except Exception as e:
            return {'error': str(e)}
        finally:
            cursor.close()
            connection.close()
    
    @staticmethod
    def cancel_booking(booking_id, user_id):
        """
        Cancel a booking
        
        Args:
            booking_id (int): ID of the booking to cancel
            user_id (int): ID of the user making the request
            
        Returns:
            bool: True if successful, False otherwise
        """
        connection = db.get_connection()
        cursor = connection.cursor()
        
        try:
            # Verify booking belongs to user
            cursor.execute("""
                UPDATE bookings 
                SET status = 'cancelled'
                WHERE id = %s AND user_id = %s
            """, (booking_id, user_id))
            
            if cursor.rowcount == 0:
                return {'error': 'Booking not found or not authorized'}, 404
                
            connection.commit()
            return {'message': 'Booking cancelled successfully'}
            
        except Exception as e:
            connection.rollback()
            return {'error': str(e)}, 500
        finally:
            cursor.close()
            connection.close()

    def get_booking_by_reference(self, booking_reference: str) -> dict:
        """Get booking details by booking reference"""
        try:
            # Extract the booking ID from the reference (format: 'BOOK-123')
            if not booking_reference.startswith('BOOK-'):
                print(f"Invalid booking reference format: {booking_reference}")
                return None
                
            try:
                booking_id = int(booking_reference.replace('BOOK-', ''))
            except ValueError:
                print(f"Invalid booking reference format: {booking_reference}")
                return None
                
            conn = self.db.get_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT 
                    b.*,
                    CONCAT('BOOK-', b.id) as booking_reference,
                    DATE_FORMAT(b.departure_time, '%Y-%m-%dT%H:%i:%sZ') as departure_time,
                    DATE_FORMAT(b.arrival_time, '%Y-%m-%dT%H:%i:%sZ') as arrival_time
                FROM bookings b
                WHERE b.id = %s
            """, (booking_id,))
            
            booking = cursor.fetchone()
            return booking
            
        except Exception as e:
            print("Error getting booking by reference:", str(e))
            return None
        finally:
            if 'cursor' in locals():
                cursor.close()
            if 'conn' in locals():
                conn.close()
