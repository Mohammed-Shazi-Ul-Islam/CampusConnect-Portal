# app.py
import streamlit as st
from event_registration import show_event_registration
import sqlite3, pandas as pd
from datetime import datetime

if "logged_in" not in st.session_state or not st.session_state.logged_in:
    # Auto-redirect to login
    st.switch_page("pages/login.py")

# THEN continue with your existing app.py code...
st.set_page_config(page_title="PESU Portal Replica", layout="wide", initial_sidebar_state="collapsed")

# Load your existing CSS
with open("style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Sidebar menu configuration (in same order as PESU)
menu_items = [
    "Home",
    "NEFT/RTGS Details",
    "Online Payments",
    "Student Grievance Redressal System",
    "My Courses",
    "Event Registration",       # ✅ Added here
    "Time Table",
    "Bank Consent",
    "My Attendance",
    "Results",
    "Seating Info",
    "Video Archives",
    "My Quizzes",
    "Entrance Exam"
]

# Initialize session_state for navigation
if "active_page" not in st.session_state:
    st.session_state.active_page = "Home"

# Sidebar layout
with st.sidebar:
    # ADDED: Display user info in sidebar
    st.write(f"**Logged in as:** {st.session_state.get('role', 'N/A')}")
    st.write(f"**User:** {st.session_state.get('user', 'N/A')}")
    
    st.markdown("<h2 class='sidebar-title'>PES UNIVERSITY</h2>", unsafe_allow_html=True)
    st.markdown("<hr>", unsafe_allow_html=True)

    # Sidebar buttons
    for item in menu_items:
        is_active = st.session_state.active_page == item
        btn_class = "menu-item-active" if is_active else "menu-item"
        if st.button(item, key=item):
            st.session_state.active_page = item
            st.rerun()
    
    # ADDED: Logout button in sidebar
    st.markdown("---")
    if st.button("🚪 Logout"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

# Database setup
DB_PATH = "events.db"

def get_all_registrations():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("""
        SELECT r.reg_id, e.event_name, r.name, r.usn, r.dept, r.email, r.registered_at
        FROM registrations r 
        JOIN events e ON r.event_id = e.event_id
        ORDER BY r.registered_at DESC
    """, conn)
    conn.close()
    return df

def get_all_events():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM events ORDER BY event_date", conn)
    conn.close()
    return df

def get_registrations_for_event(event_id):
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM registrations WHERE event_id = ?", conn, params=(event_id,))
    conn.close()
    return df

def delete_event(event_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM registrations WHERE event_id = ?", (event_id,))
    c.execute("DELETE FROM events WHERE event_id = ?", (event_id,))
    conn.commit()
    conn.close()

# Main area content rendering
page = st.session_state.active_page

if page == "Home":
    st.markdown("<h1 class='page-title'>🏫 PESU Home</h1>", unsafe_allow_html=True)
    st.markdown("Welcome to the PES University Student Portal Replica.")
    # ADDED: Display user info on home page
    st.info(f"You are logged in as: **{st.session_state.role} - {st.session_state.user}**")

elif page == "Event Registration":
    show_event_registration()

elif page == "Results":
    st.markdown("<h1 class='page-title'>📊 Results</h1>", unsafe_allow_html=True)
    st.info("Result details will appear here (demo section).")

elif page == "My Courses":
    st.markdown("<h1 class='page-title'>📚 My Courses</h1>", unsafe_allow_html=True)
    st.info("Course information will be displayed here.")

elif page == "My Attendance":
    st.markdown("<h1 class='page-title'>🗓️ My Attendance</h1>", unsafe_allow_html=True)
    st.info("Attendance data can be integrated here later.")

elif page == "Time Table":
    st.markdown("<h1 class='page-title'>📅 Time Table</h1>", unsafe_allow_html=True)
    st.info("Timetable feature placeholder.")

elif page == "Admin":
    st.markdown("<h1 class='page-title'>🛠️ Admin Panel</h1>", unsafe_allow_html=True)
    events = get_all_events()
    if events.empty:
        st.info("No events found.")
    else:
        for _, ev in events.iterrows():
            with st.expander(f"{ev['event_name']} — {ev['event_date']} ({ev['venue']})"):
                st.markdown(f"**Description:** {ev['description'] or '—'}")
                regs = get_registrations_for_event(ev['event_id'])
                if regs.empty:
                    st.warning("No registrations yet.")
                else:
                    st.dataframe(regs[['name','usn','dept','email','registered_at']])
                if st.button("🗑 Delete Event", key=f"del_{ev['event_id']}"):
                    delete_event(ev['event_id'])
                    st.success("Event deleted.")
                    st.rerun()