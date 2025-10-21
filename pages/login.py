# pages/login.py
import streamlit as st
import mysql.connector
import hashlib
from database import get_connection

# Page config - MUST BE FIRST
st.set_page_config(
    page_title="Login | PESU Portal", 
    page_icon="🔐",
    layout="centered"
)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Initialize session state
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "role" not in st.session_state:
    st.session_state.role = None

# Apply background styling
st.markdown("""
<div class="login-background">
""", unsafe_allow_html=True)

# Main login container
st.markdown("""
<div class="login-container">
    <h2 style="text-align: center; color: #003366; margin-bottom: 2rem;">
        PES UNIVERSITY<br>
        <small style="font-size: 1rem;">Welcome</small>
    </h2>
""", unsafe_allow_html=True)

# Role Selection - Center aligned
role = st.radio(
    "Login as:",
    ["Student", "Organizer", "Admin"],
    horizontal=True
)

st.markdown("---")

# =============== STUDENT LOGIN ===============
if role == "Student":
    username = st.text_input("PESU ID")
    password = st.text_input("Password", type="password")
    
    if st.button("Login", key="student_login", use_container_width=True):
        if username and password:
            if username.startswith("PES") and len(username) == 13:
                st.session_state.logged_in = True
                st.session_state.role = "Student"
                st.session_state.user = username
                st.success("Login successful!")
                st.switch_page("app.py")
            else:
                st.error("Invalid PESU ID format")
        else:
            st.error("Please fill all fields")

# =============== ORGANIZER LOGIN ===============
elif role == "Organizer":
    name = st.text_input("Organizer Name")
    password = st.text_input("Password", type="password")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Login", key="organizer_login", use_container_width=True):
            if name and password:
                conn = get_connection()
                cursor = conn.cursor(dictionary=True)

                cursor.execute("""
                    SELECT u.user_id, u.name, u.password, o.organizer_id, o.approved
                    FROM User u
                    JOIN Organizer o ON o.user_id = u.user_id
                    WHERE u.name = %s
                """, (name,))

                organizer = cursor.fetchone()
                cursor.close()
                conn.close()

                if organizer:
                    hashed_input = hash_password(password)
                    if hashed_input == organizer["password"]:
                        if organizer["approved"]:
                            st.session_state.logged_in = True
                            st.session_state.role = "Organizer"
                            st.session_state.user = name
                            st.session_state.organizer_id = organizer["organizer_id"]
                            st.success("Login successful!")
                            st.switch_page("app.py")
                        else:
                            st.warning("Awaiting Admin Approval")
                    else:
                        st.error("Incorrect password")
                else:
                    st.error("Organizer not found")
            else:
                st.error("Please fill all fields")
    
    with col2:
        if st.button("Register", key="organizer_register", use_container_width=True):
            st.switch_page("pages/organizer_register.py")

# =============== ADMIN LOGIN ===============
elif role == "Admin":
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    
    if st.button("Login", key="admin_login", use_container_width=True):
        if username and password:
            # Fixed: Using the exact credentials from admin_panel.py
            if username == "root" and password == "shazi":
                st.session_state.logged_in = True
                st.session_state.role = "Admin"
                st.session_state.user = "root"
                st.success("Welcome Admin!")
                st.switch_page("pages/admin_panel.py")
            else:
                st.error("Invalid credentials")
        else:
            st.error("Please fill all fields")

st.markdown("</div></div>", unsafe_allow_html=True)