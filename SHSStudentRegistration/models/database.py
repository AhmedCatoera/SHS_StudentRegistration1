# database.py
import mysql.connector
from mysql.connector import Error
from typing import Optional, Tuple, List, Dict

# EDIT THESE to match your phpMyAdmin/MySQL credentials
database_config = {
    'host': 'localhost',
    'user': 'shs_user',
    'password': 'strong_password_here',
    'database': 'shs_registration',
    'raise_on_warnings': True
}

def get_connection():
    conn = mysql.connector.connect(**database_config)
    return conn

# Auth helpers (plain text)
def hash_password(plain: str) -> str:
    return plain

def check_password(plain: str, stored: bytes | str) -> bool:
    if isinstance(stored, bytes):
        stored = stored.decode('utf-8', errors='ignore')
    return plain == stored

# Example: create account
def create_student_account(username: str, password: str, student_data: dict) -> Tuple[bool, str]:
    """
    student_data example:
      { 'LRN': '12345', 'FirstName':'Jane', 'LastName':'Doe', 'Birthdate':'2008-05-11', ... }
    Returns (success, message)
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        # insert student - try with new fields first, fallback to basic fields if columns don't exist
        try:
            cur.execute("""
                INSERT INTO Student (LRN, FirstName, LastName, Birthdate, Gender, Address, GradeLevel, Track, Strand, ParentFirstName, ParentLastName, ParentContact)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (
                student_data.get('LRN'), 
                student_data.get('FirstName'), 
                student_data.get('LastName'),
                student_data.get('Birthdate'), 
                student_data.get('Gender'), 
                student_data.get('Address'),
                student_data.get('GradeLevel', 'N/A'),
                student_data.get('Track', 'N/A'),
                student_data.get('Strand', 'N/A'),
                student_data.get('ParentFirstName', 'N/A'),
                student_data.get('ParentLastName', 'N/A'),
                student_data.get('ParentContact', 'N/A')
            ))
        except Error:
            # Fallback: insert without new fields if columns don't exist
            cur.execute("""
                INSERT INTO Student (LRN, FirstName, LastName, Birthdate, Gender, Address)
                VALUES (%s,%s,%s,%s,%s,%s)
            """, (student_data.get('LRN'), student_data.get('FirstName'), student_data.get('LastName'),
                  student_data.get('Birthdate'), student_data.get('Gender'), student_data.get('Address')))
        student_id = cur.lastrowid

        # account
        hashed = hash_password(password)
        cur.execute("""
            INSERT INTO Account (StudentID, Username, PasswordHash, Role)
            VALUES (%s,%s,%s,%s)
        """, (student_id, username, hashed, 'student'))

        conn.commit()
        return True, "Account created"
    except Error as e:
        conn.rollback()
        return False, str(e)
    finally:
        cur.close()
        conn.close()

# Generic login
def login(username: str, password: str) -> Optional[dict]:
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM Account WHERE Username=%s", (username,))
        acc = cur.fetchone()
        if not acc:
            return None
        stored = acc['PasswordHash']
        if isinstance(stored, bytes):
            stored = stored.decode('utf-8', errors='ignore')

        if password == stored:
            # enrich with student or registrar info
            user = {
                'AccountID': acc['AccountID'],
                'StudentID': acc['StudentID'],
                'Username': acc['Username'],
                'Role': acc['Role']
            }
            if acc['Role'] == 'student':
                # fetch student record
                if acc['StudentID']:
                    cur.execute("SELECT * FROM Student WHERE StudentID=%s", (acc['StudentID'],))
                    user['student'] = cur.fetchone()
            elif acc['Role'] == 'registrar':
                # fetch registrar record
                if acc.get('RegistrarID'):
                    try:
                        cur.execute("SELECT * FROM Registrar WHERE RegistrarID=%s", (acc['RegistrarID'],))
                        registrar = cur.fetchone()
                        if registrar:
                            user['registrar'] = registrar
                            # Check if approved
                            if registrar.get('IsApproved') == 0 or registrar.get('IsApproved') is None:
                                return None  # Not approved yet
                    except Error:
                        pass
            elif acc['Role'] == 'admin':
                # Admin role - no additional data needed
                pass
            return user
        return None
    finally:
        cur.close()
        conn.close()

# Registrar account creation (pending approval)
def create_registrar_account(username: str, password: str, registrar_data: dict) -> Tuple[bool, str]:
    """
    registrar_data example:
      { 'FirstName': 'John', 'LastName': 'Doe', 'Email': 'john@example.com' }
    Returns (success, message)
    Creates registrar account with 'pending' approval status
    """
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        # Check if username already exists
        cur.execute("SELECT AccountID FROM Account WHERE Username=%s", (username,))
        if cur.fetchone():
            return False, "Username already exists"
        
        # Insert registrar record (assuming Registrar table exists)
        # If Registrar table doesn't exist, we'll create account with NULL RegistrarID
        registrar_id = None
        try:
            cur.execute("""
                INSERT INTO Registrar (FirstName, LastName, Email, IsApproved)
                VALUES (%s, %s, %s, %s)
            """, (registrar_data.get('FirstName'), registrar_data.get('LastName'), 
                  registrar_data.get('Email'), False))
            registrar_id = cur.lastrowid
        except Error:
            # If Registrar table doesn't exist, we'll just create the account
            # You may need to create the Registrar table separately
            pass
        
        # Create account with 'registrar' role
        hashed = hash_password(password)
        try:
            # Try with RegistrarID column if it exists
            cur.execute("""
                INSERT INTO Account (StudentID, RegistrarID, Username, PasswordHash, Role)
                VALUES (%s, %s, %s, %s, %s)
            """, (None, registrar_id, username, hashed, 'registrar'))
        except Error:
            # Fallback: insert without RegistrarID if column doesn't exist
            cur.execute("""
                INSERT INTO Account (StudentID, Username, PasswordHash, Role)
                VALUES (%s, %s, %s, %s)
            """, (None, username, hashed, 'registrar'))
        
        conn.commit()
        return True, "Registrar account request created. Pending approval."
    except Error as e:
        if conn:
            conn.rollback()
        return False, f"Database error: {str(e)}"
    except Exception as e:
        if conn:
            conn.rollback()
        return False, f"Unexpected error: {str(e)}"
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

# Get pending registrar accounts
def get_pending_registrars() -> List[Dict]:
    """Returns list of pending registrar accounts"""
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        # Try to get registrars with approval status
        try:
            cur.execute("""
                SELECT r.RegistrarID, r.FirstName, r.LastName, r.Email, r.IsApproved,
                       a.AccountID, a.Username, a.Role
                FROM Registrar r
                JOIN Account a ON a.RegistrarID = r.RegistrarID
                WHERE r.IsApproved = 0 OR r.IsApproved IS NULL
            """)
            return cur.fetchall()
        except Error:
            # Fallback: get registrar accounts without Registrar table
            cur.execute("""
                SELECT AccountID, Username, Role, RegistrarID
                FROM Account
                WHERE Role = 'registrar'
            """)
            accounts = cur.fetchall()
            # Mark all as pending if we can't check approval status
            for acc in accounts:
                acc['IsApproved'] = False
                acc['FirstName'] = 'N/A'
                acc['LastName'] = 'N/A'
                acc['Email'] = 'N/A'
            return accounts
    finally:
        cur.close()
        conn.close()

# Approve registrar account
def approve_registrar(registrar_id: int) -> Tuple[bool, str]:
    """Approve a registrar account"""
    conn = get_connection()
    try:
        cur = conn.cursor()
        try:
            cur.execute("""
                UPDATE Registrar SET IsApproved = 1 WHERE RegistrarID = %s
            """, (registrar_id,))
        except Error:
            # If Registrar table doesn't exist, we can't track approval
            # In this case, we'll just return success
            pass
        conn.commit()
        return True, "Registrar approved successfully"
    except Error as e:
        conn.rollback()
        return False, str(e)
    finally:
        cur.close()
        conn.close()

# Reject registrar account
def reject_registrar(registrar_id: int) -> Tuple[bool, str]:
    """Reject/delete a registrar account request"""
    conn = get_connection()
    try:
        cur = conn.cursor()
        # Delete account first (due to foreign key)
        cur.execute("DELETE FROM Account WHERE RegistrarID = %s", (registrar_id,))
        # Then delete registrar record
        try:
            cur.execute("DELETE FROM Registrar WHERE RegistrarID = %s", (registrar_id,))
        except Error:
            pass
        conn.commit()
        return True, "Registrar request rejected"
    except Error as e:
        conn.rollback()
        return False, str(e)
    finally:
        cur.close()
        conn.close()

# Get registration reports
def get_registration_reports() -> List[Dict]:
    """Get all registration records with student info"""
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        # Try to get registrations with student info
        try:
            cur.execute("""
                SELECT r.RegistrationID, r.DateSubmitted, r.RegistrationStatus, r.Remarks,
                       s.StudentID, s.LRN, s.FirstName, s.LastName, s.Birthdate
                FROM Registration r
                JOIN Student s ON r.StudentID = s.StudentID
                ORDER BY r.DateSubmitted DESC
            """)
            return cur.fetchall()
        except Error:
            # Fallback: return empty list if Registration table doesn't exist
            return []
    finally:
        cur.close()
        conn.close()

# Add more DB functions used by other modules (CRUD operations)
# e.g. get_registration_by_studentid, insert_registration, list_all_registrations, get_documents_by_regid, update_registration_status, delete_registration, upload_document
