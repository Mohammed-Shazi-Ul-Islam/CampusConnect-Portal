# pages/admin_panel.py
import streamlit as st
from database import get_connection

st.set_page_config(page_title="Admin Panel | PESU Portal", layout="wide")

if "role" not in st.session_state or st.session_state.role != "Admin":
    st.error("🚫 Unauthorized Access. Admins only.")
    st.stop()

st.markdown(
    """
    <div style="display:flex; justify-content:space-between; align-items:center;">
        <h2>🧑‍💼 Organizer Approval Panel</h2>
        <div style="text-align:right;">
            <b>Admin:</b> root<br>
            <b>Status:</b> Authorized ✅
        </div>
    </div>
    <hr>
    """,
    unsafe_allow_html=True
)

conn = get_connection()
cursor = conn.cursor(dictionary=True)

cursor.execute("""
    SELECT o.organizer_id, u.name, o.department, o.approved
    FROM Organizer o
    JOIN User u ON o.user_id = u.user_id
""")

organizers = cursor.fetchall()

if not organizers:
    st.info("No organizers registered yet.")
else:
    for org in organizers:
        col1, col2, col3, col4 = st.columns([2, 2, 1, 1])
        with col1:
            st.write(org["name"])
        with col2:
            st.write(org["department"])
        with col3:
            st.write("✅ Approved" if org["approved"] else "⏳ Pending")
        with col4:
            if not org["approved"]:
                if st.button(f"Approve {org['name']}", key=f"approve_{org['organizer_id']}"):
                    cursor.execute(
                        "UPDATE Organizer SET approved = TRUE WHERE organizer_id = %s",
                        (org["organizer_id"],)
                    )
                    conn.commit()
                    st.success(f"Approved {org['name']}")
                    st.rerun()

cursor.close()
conn.close()
