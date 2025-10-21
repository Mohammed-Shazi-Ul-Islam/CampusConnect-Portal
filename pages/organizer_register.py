# pages/organizer_register.py
import streamlit as st
import hashlib
from database import get_connection

st.set_page_config(page_title="Organizer Registration | PESU Portal", page_icon="📝", layout="centered")

# Apply the same background styling as login page
st.markdown("""
<div class="login-background">
    <div class="login-container">
        <h2 style="text-align: center; color: #003366; margin-bottom: 2rem;">📝 Organizer Registration</h2>
""", unsafe_allow_html=True)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ADD EMAIL FIELD
name = st.text_input("Full Name")
email = st.text_input("Email")  # ADD THIS LINE
department = st.text_input("Department")
password = st.text_input("Set Password", type="password")

if st.button("Register Organizer"):
    if not name or not email or not department or not password:  # UPDATED VALIDATION
        st.warning("Please fill all fields.")
    else:
        conn = get_connection()
        cursor = conn.cursor()

        try:
            # Insert into User table WITH EMAIL
            hashed_pwd = hash_password(password)
            cursor.execute("INSERT INTO User (name, email, password) VALUES (%s, %s, %s)", 
                         (name, email, hashed_pwd))  # ADDED EMAIL
            user_id = cursor.lastrowid

            # Insert into Organizer (pending approval)
            cursor.execute("""
                INSERT INTO Organizer (user_id, department, approved)
                VALUES (%s, %s, FALSE)
            """, (user_id, department))

            conn.commit()
            st.success("✅ Registration submitted successfully! Awaiting Admin approval.")
            st.info("Once approved, you can log in as an Organizer from the login page.")
            
        except mysql.connector.Error as e:
            st.error(f"❌ Registration failed: {e}")
        finally:
            cursor.close()
            conn.close()

# ADD BACK TO LOGIN BUTTON
if st.button("🔙 Back to Login"):
    st.switch_page("pages/login.py")

st.markdown("</div></div>", unsafe_allow_html=True)