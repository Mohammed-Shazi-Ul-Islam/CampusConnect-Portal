# database.py
import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="shazi",
        database="college_event_system"
    )

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        ALTER TABLE Organizer 
        ADD COLUMN IF NOT EXISTS approved BOOLEAN DEFAULT FALSE
    """)

    conn.commit()
    cursor.close()
    conn.close()
