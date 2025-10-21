import streamlit as st
import pandas as pd
import mysql.connector
from datetime import datetime

# ---------- MySQL Database Connection ----------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",              
        password="shazi", 
        database="college_event_system"
    )

# ---------- Utility Functions ----------
def get_events():
    conn = get_connection()
    query = """
        SELECT e.event_id, e.title, e.description, e.event_date, e.event_time, e.venue_id, v.name AS venue
        FROM Event e
        LEFT JOIN Venue v ON e.venue_id = v.venue_id
        ORDER BY e.event_date;
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

def register_student(student_id, event_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO Event_Registration (student_id, event_id, date_registered)
        VALUES (%s, %s, CURDATE())
    """, (student_id, event_id))
    conn.commit()
    conn.close()

def add_event(title, description, event_date, event_time, venue_name, organizer_id, category_name):
    conn = get_connection()
    c = conn.cursor()

    # Ensure venue exists or create it
    c.execute("SELECT venue_id FROM Venue WHERE name = %s", (venue_name,))
    venue = c.fetchone()
    if not venue:
        c.execute("INSERT INTO Venue (name, capacity) VALUES (%s, %s)", (venue_name, 100))
        conn.commit()
        venue_id = c.lastrowid
    else:
        venue_id = venue[0]

    # Ensure category exists or create it
    c.execute("SELECT category_id FROM Event_Category WHERE category_name = %s", (category_name,))
    cat = c.fetchone()
    if not cat:
        c.execute("INSERT INTO Event_Category (category_name) VALUES (%s)", (category_name,))
        conn.commit()
        category_id = c.lastrowid
    else:
        category_id = cat[0]

    # Insert new event with formatted time
    c.execute("""
        INSERT INTO Event (title, description, event_date, event_time, venue_id, organizer_id, category_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (title, description, event_date, event_time, venue_id, organizer_id, category_id))
    conn.commit()
    conn.close()

# NEW FUNCTIONS FOR ADMIN CRUD OPERATIONS
def get_all_event_registrations():
    """Get all event registrations with student and event details"""
    conn = get_connection()
    query = """
        SELECT 
            er.registration_id,
            er.date_registered,
            e.title as event_title,
            e.event_date,
            e.event_time,
            u.name as student_name,
            u.email as student_email,
            s.reg_no as student_reg_no
        FROM Event_Registration er
        JOIN Event e ON er.event_id = e.event_id
        JOIN Student s ON er.student_id = s.student_id
        JOIN User u ON s.user_id = u.user_id
        ORDER BY er.date_registered DESC
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

def delete_registration(registration_id):
    """Delete a specific registration"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM Event_Registration WHERE registration_id = %s", (registration_id,))
    conn.commit()
    conn.close()

def update_registration(registration_id, new_event_id):
    """Update a registration to a different event"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE Event_Registration SET event_id = %s WHERE registration_id = %s", 
              (new_event_id, registration_id))
    conn.commit()
    conn.close()

def get_student_registrations(student_id):
    """Get all registrations for a specific student"""
    conn = get_connection()
    query = """
        SELECT 
            er.registration_id,
            e.title as event_title,
            e.event_date,
            er.date_registered
        FROM Event_Registration er
        JOIN Event e ON er.event_id = e.event_id
        WHERE er.student_id = %s
        ORDER BY e.event_date DESC
    """
    df = pd.read_sql(query, conn, params=(student_id,))
    conn.close()
    return df

# ---------- Streamlit UI ----------
def show_event_registration():
    # Security check - ensure user is logged in
    if "logged_in" not in st.session_state or not st.session_state.logged_in:
        st.error("🔒 Please log in to access event registration.")
        st.page_link("pages/login.py", label="Go to Login")
        return
    
    st.markdown("<h1 class='page-title'>🎉 Event Registration</h1>", unsafe_allow_html=True)
    
    # Get user role from session state
    user_role = st.session_state.get("role", None)
    user_name = st.session_state.get("user", "")
    
    if not user_role:
        st.error("Please log in to access event registration.")
        return
    
    st.info(f"Logged in as: **{user_role} - {user_name}**")
    
    events_df = get_events()

    # ---------------- ORGANIZER SECTION ----------------
    if user_role == "Organizer":
        st.subheader("📋 Add New Event")
        
        with st.form("add_event_form"):
            title = st.text_input("Event Title *", placeholder="Enter event title")
            description = st.text_area("Description", placeholder="Enter event description")
            
            col1, col2 = st.columns([2, 1])
            with col1:
                event_date = st.date_input("Event Date *", datetime.today())
            with col2:
                # USE TIME INPUT INSTEAD OF TEXT INPUT
                event_time = st.time_input("Event Time *", datetime.now().time())
            
            venue = st.text_input("Venue *", placeholder="Enter venue name")
            category = st.text_input("Category *", placeholder="e.g., Tech, Sports, Cultural")

            if st.form_submit_button("➕ Add Event"):
                if title and venue and category:
                    # Get organizer_id from session state
                    organizer_id = st.session_state.get("organizer_id", 1)
                    
                    # Convert time to string format that MySQL accepts
                    time_str = event_time.strftime("%H:%M:%S")
                    
                    add_event(title, description, str(event_date), time_str, venue, organizer_id, category)
                    st.success("✅ Event added successfully!")
                    st.rerun()
                else:
                    st.error("❌ Please fill all required fields (*).")

        st.markdown("---")
        st.subheader("📊 Current Events")
        if events_df.empty:
            st.info("No events yet. Add your first event above!")
        else:
            # Display events in a nicer format
            for _, event in events_df.iterrows():
                with st.expander(f"**{event['title']}** - {event['event_date']}"):
                    st.write(f"**Time:** {event['event_time']}")
                    st.write(f"**Venue:** {event['venue']}")
                    st.write(f"**Description:** {event['description'] or 'No description'}")

    # ---------------- STUDENT SECTION ----------------
    elif user_role == "Student":
        st.subheader("🎓 Register for Events")
        
        # First show student's current registrations
        st.write("### My Current Registrations")
        
        # Get student ID (placeholder - you'll need to implement this based on your session)
        student_id = 1  # Replace with actual student_id from session
        
        my_registrations = get_student_registrations(student_id)
        
        if my_registrations.empty:
            st.info("You haven't registered for any events yet.")
        else:
            for _, reg in my_registrations.iterrows():
                st.write(f"✅ **{reg['event_title']}** - {reg['event_date']} (Registered: {reg['date_registered']})")
        
        st.markdown("---")
        
        # Then show available events for registration
        if events_df.empty:
            st.info("No events available for registration.")
        else:
            # Display available events
            st.write("### Available Events:")
            for _, event in events_df.iterrows():
                with st.expander(f"**{event['title']}** - {event['event_date']} at {event['venue']}"):
                    st.write(f"**Time:** {event['event_time']}")
                    st.write(f"**Description:** {event['description'] or 'No description available'}")
                    
                    # Registration form for each event
                    with st.form(key=f"reg_form_{event['event_id']}"):
                        st.write(f"Register for: **{event['title']}**")
                        name = st.text_input("Full Name *", key=f"name_{event['event_id']}")
                        reg_no = st.text_input("Registration Number *", key=f"reg_{event['event_id']}")
                        email = st.text_input("Email *", key=f"email_{event['event_id']}")
                        
                        if st.form_submit_button("Register for this Event"):
                            if name and reg_no and email:
                                conn = get_connection()
                                c = conn.cursor()

                                try:
                                    # Ensure user and student record exist
                                    c.execute("INSERT IGNORE INTO User (name, email, password, role) VALUES (%s, %s, %s, 'student')",
                                            (name, email, 'default123'))
                                    conn.commit()
                                    c.execute("SELECT user_id FROM User WHERE email = %s", (email,))
                                    user_id = c.fetchone()[0]

                                    c.execute("INSERT IGNORE INTO Student (user_id, reg_no) VALUES (%s, %s)", (user_id, reg_no))
                                    conn.commit()

                                    # Get student_id
                                    c.execute("SELECT student_id FROM Student WHERE user_id = %s", (user_id,))
                                    student_id = c.fetchone()[0]

                                    # Register for event
                                    register_student(student_id, event['event_id'])
                                    st.success(f"✅ {name} registered successfully for {event['title']}!")
                                    
                                except Exception as e:
                                    st.error(f"❌ Registration failed: {e}")
                                finally:
                                    conn.close()
                            else:
                                st.error("❌ Please fill all required fields (*).")

    # ---------------- ADMIN SECTION ----------------
    elif user_role == "Admin":
        st.subheader("👨‍💼 Admin Event Management")
        
        # Tab interface for different admin functions
        tab1, tab2, tab3 = st.tabs(["📊 Event Registrations", "🎯 Manage Registrations", "📈 Statistics"])
        
        with tab1:
            st.subheader("All Event Registrations")
            
            # Get all registrations
            registrations_df = get_all_event_registrations()
            
            if registrations_df.empty:
                st.info("No event registrations found.")
            else:
                # Display in a nice table
                st.dataframe(
                    registrations_df,
                    use_container_width=True,
                    column_config={
                        "registration_id": "Registration ID",
                        "event_title": "Event",
                        "event_date": "Event Date",
                        "event_time": "Time",
                        "student_name": "Student Name",
                        "student_email": "Email",
                        "student_reg_no": "Registration No",
                        "date_registered": "Registered On"
                    }
                )
                
                # Download option
                csv = registrations_df.to_csv(index=False)
                st.download_button(
                    label="📥 Download All Registrations (CSV)",
                    data=csv,
                    file_name="event_registrations.csv",
                    mime="text/csv"
                )
        
        with tab2:
            st.subheader("Manage Registrations")
            
            # Get all registrations for management
            registrations_df = get_all_event_registrations()
            
            if registrations_df.empty:
                st.info("No registrations to manage.")
            else:
                # Search and filter options
                col1, col2 = st.columns(2)
                with col1:
                    search_name = st.text_input("🔍 Search by Student Name")
                with col2:
                    search_event = st.text_input("🔍 Search by Event Name")
                
                # Filter registrations
                filtered_df = registrations_df
                if search_name:
                    filtered_df = filtered_df[filtered_df['student_name'].str.contains(search_name, case=False, na=False)]
                if search_event:
                    filtered_df = filtered_df[filtered_df['event_title'].str.contains(search_event, case=False, na=False)]
                
                if filtered_df.empty:
                    st.warning("No registrations match your search criteria.")
                else:
                    st.write(f"**Found {len(filtered_df)} registration(s)**")
                    
                    # Display each registration with management options
                    for _, reg in filtered_df.iterrows():
                        with st.expander(f"**{reg['student_name']}** - {reg['event_title']} ({reg['event_date']})"):
                            col1, col2, col3 = st.columns([3, 1, 1])
                            
                            with col1:
                                st.write(f"**Student:** {reg['student_name']}")
                                st.write(f"**Email:** {reg['student_email']}")
                                st.write(f"**Reg No:** {reg['student_reg_no']}")
                                st.write(f"**Event:** {reg['event_title']}")
                                st.write(f"**Event Date:** {reg['event_date']} {reg['event_time']}")
                                st.write(f"**Registered On:** {reg['date_registered']}")
                            
                            with col2:
                                # Update registration - move to different event
                                st.write("**Change Event:**")
                                all_events = get_events()
                                event_options = {row['title']: row['event_id'] for _, row in all_events.iterrows()}
                                current_event = reg['event_title']
                                
                                new_event = st.selectbox(
                                    "Select New Event",
                                    options=list(event_options.keys()),
                                    index=list(event_options.keys()).index(current_event) if current_event in event_options else 0,
                                    key=f"event_select_{reg['registration_id']}"
                                )
                                
                                if st.button("🔄 Update", key=f"update_{reg['registration_id']}"):
                                    if new_event != current_event:
                                        update_registration(reg['registration_id'], event_options[new_event])
                                        st.success(f"✅ Updated {reg['student_name']}'s registration to {new_event}")
                                        st.rerun()
                            
                            with col3:
                                # Delete registration
                                st.write("**Danger Zone:**")
                                if st.button("🗑️ Delete", key=f"delete_{reg['registration_id']}"):
                                    delete_registration(reg['registration_id'])
                                    st.error(f"❌ Deleted registration for {reg['student_name']}")
                                    st.rerun()
        
        with tab3:
            st.subheader("Registration Statistics")
            
            registrations_df = get_all_event_registrations()
            
            if registrations_df.empty:
                st.info("No registration data available.")
            else:
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    total_registrations = len(registrations_df)
                    st.metric("Total Registrations", total_registrations)
                
                with col2:
                    unique_students = registrations_df['student_email'].nunique()
                    st.metric("Unique Students", unique_students)
                
                with col3:
                    unique_events = registrations_df['event_title'].nunique()
                    st.metric("Events with Registrations", unique_events)
                
                # Popular events
                st.subheader("📈 Most Popular Events")
                event_counts = registrations_df['event_title'].value_counts().head(5)
                st.bar_chart(event_counts)

    # ---------------- UNKNOWN ROLE ----------------
    else:
        st.error("Unknown user role. Please contact administrator.")