import jwt
import bcrypt
import datetime
from functools import wraps
from flask import request, jsonify
from db import Database
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

db = Database()

def generate_token(user_id):
    """Generate JWT token for a user"""
    try:
        payload = {
            'exp': datetime.datetime.utcnow() + datetime.timedelta(seconds=int(os.getenv('JWT_EXPIRATION', 86400))),
            'iat': datetime.datetime.utcnow(),
            'sub': user_id
        }
        return jwt.encode(
            payload,
            os.getenv('JWT_SECRET'),
            algorithm='HS256'
        )
    except Exception as e:
        return str(e)

def verify_token(token):
    """Verify JWT token"""
    try:
        payload = jwt.decode(token, os.getenv('JWT_SECRET'), algorithms=['HS256'])
        return payload['sub']
    except jwt.ExpiredSignatureError:
        return 'Token expired. Please log in again.'
    except jwt.InvalidTokenError:
        return 'Invalid token. Please log in again.'

def hash_password(password):
    """Hash a password for storing"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(stored_password, provided_password):
    """Verify a stored password against one provided by user"""
    print(f"[DEBUG] verify_password called with stored_password: {stored_password[:10]}..., provided_password: {provided_password}")
    try:
        result = bcrypt.checkpw(provided_password.encode('utf-8'), stored_password.encode('utf-8'))
        print(f"[DEBUG] bcrypt.checkpw result: {result}")
        return result
    except Exception as e:
        print(f"[DEBUG] Error in verify_password: {str(e)}")
        return False

def token_required(f):
    """Decorator to verify JWT token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            token = auth_header.split(" ")[1] if len(auth_header.split(" ")) > 1 else None
        
        if not token:
            return jsonify({'message': 'Token is missing!', 'status': 401}), 401
        
        try:
            # Decode the token
            data = jwt.decode(token, os.getenv('JWT_SECRET'), algorithms=['HS256'])
            user_id = int(data['sub'])  # Ensure user ID is an integer
            
            # Get the full user object from the database
            connection = db.get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.execute("SELECT id, username, email, full_name FROM users WHERE id = %s", (user_id,))
            user = cursor.fetchone()
            cursor.close()
            connection.close()
            
            if not user:
                return jsonify({'message': 'User not found!', 'status': 401}), 401
                
            print(f"Token decoded successfully. User: {user}")
            return f(user, *args, **kwargs)
            
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token has expired!', 'status': 401}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'Invalid token!', 'status': 401}), 401
        except Exception as e:
            print(f"Token validation error: {str(e)}")
            return jsonify({'message': 'Token validation failed!', 'status': 401}), 401
    
    return decorated

def register_user(username, email, password, full_name=None):
    """Register a new user"""
    connection = db.get_connection()
    cursor = connection.cursor(dictionary=True)
    
    try:
        # Check if user already exists
        cursor.execute("SELECT id FROM users WHERE username = %s OR email = %s", (username, email))
        if cursor.fetchone():
            return {'error': 'Username or email already exists'}, 400
        
        # Hash password
        hashed_password = hash_password(password)
        
        # Insert new user
        cursor.execute(
            """
            INSERT INTO users (username, email, password_hash, full_name)
            VALUES (%s, %s, %s, %s)
            """,
            (username, email, hashed_password, full_name)
        )
        
        user_id = cursor.lastrowid
        connection.commit()
        
        # Generate token
        token = generate_token(user_id)
        
        return {
            'message': 'User registered successfully',
            'token': token,
            'user_id': user_id
        }, 201
        
    except Exception as e:
        connection.rollback()
        import traceback
        traceback.print_exc()
        return {'error': str(e)}, 500
    finally:
        cursor.close()
        connection.close()

def login_user(identifier, password):
    """Authenticate a user by username or email"""
    print(f"[DEBUG] Login attempt for identifier: {identifier}")
    connection = db.get_connection()
    cursor = connection.cursor(dictionary=True)
    
    try:
        # Try to get user by username or email
        cursor.execute(
            "SELECT id, username, email, password_hash, full_name FROM users WHERE username = %s OR email = %s",
            (identifier, identifier)
        )
        user = cursor.fetchone()
        print(f"[DEBUG] User found in DB: {user is not None}")
        
        if not user:
            print("[DEBUG] No user found with the provided identifier")
            return {'error': 'Invalid username or password'}, 401
        
        print(f"[DEBUG] Stored hash: {user['password_hash']}")
        print(f"[DEBUG] Password verification in progress...")
        is_password_valid = verify_password(user['password_hash'], password)
        print(f"[DEBUG] Password verification result: {is_password_valid}")
        
        if not is_password_valid:
            print("[DEBUG] Password verification failed")
            return {'error': 'Invalid username or password'}, 401
        
        # Generate token
        token = generate_token(user['id'])
        
        # Store session (optional: for token invalidation)
        cursor.execute(
            """
            INSERT INTO user_sessions (user_id, token, expires_at)
            VALUES (%s, %s, DATE_ADD(NOW(), INTERVAL %s SECOND))
            """,
            (user['id'], token, os.getenv('JWT_EXPIRATION', 86400))
        )
        connection.commit()
        
        return {
            'message': 'Logged in successfully',
            'token': token,
            'user': {
                'id': user['id'],
                'username': user['username'],
                'email': user['email'],
                'full_name': user['full_name']
            }
        }
        
    except Exception as e:
        connection.rollback()
        import traceback
        traceback.print_exc()
        print(f"[Auth] Error during login: {e}")
        return {'error': str(e)}, 500
    finally:
        cursor.close()
        connection.close()

def get_current_user(user_id):
    """Get current user details"""
    connection = db.get_connection()
    cursor = connection.cursor(dictionary=True)
    
    try:
        cursor.execute(
            "SELECT id, username, email, full_name, created_at FROM users WHERE id = %s",
            (user_id,)
        )
        user = cursor.fetchone()
        
        if not user:
            return {'error': 'User not found'}, 404
            
        return {'user': user}
        
    except Exception as e:
        return {'error': str(e)}, 500
    finally:
        cursor.close()
        connection.close()
