import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

# ---------------- DATABASE ----------------

conn = sqlite3.connect("blood_donor.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS donors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    age INTEGER,
    blood_group TEXT,
    city TEXT,
    phone TEXT,
    last_donation TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_name TEXT,
    blood_group TEXT,
    hospital TEXT,
    contact TEXT
)
""")

conn.commit()

# ---------------- APP ----------------

st.set_page_config(
    page_title="Smart Blood Donor Network",
    page_icon="🩸",
    layout="wide"
)

st.title("🩸 Smart Blood Donor Network")

menu = st.sidebar.selectbox(
    "Navigation",
    [
        "Home",
        "Register Donor",
        "Search Donor",
        "Emergency Request",
        "Eligibility Checker",
        "Analytics"
    ]
)

# ---------------- HOME ----------------

if menu == "Home":

    st.header("Welcome")

    st.markdown("""
    Smart Blood Donor Network helps connect blood donors
    with patients during emergencies.

    Features:
    - Donor Registration
    - Donor Search
    - Emergency Requests
    - Eligibility Checker
    - Analytics Dashboard
    """)

# ---------------- REGISTER ----------------

elif menu == "Register Donor":

    st.header("Register Donor")

    name = st.text_input("Name")
    age = st.number_input("Age", 18, 100)
    blood_group = st.selectbox(
        "Blood Group",
        ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
    )
    city = st.text_input("City")
    phone = st.text_input("Phone Number")
    last_donation = st.date_input("Last Donation Date")

    if st.button("Register"):

        cursor.execute("""
        INSERT INTO donors
        (name, age, blood_group, city, phone, last_donation)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            name,
            age,
            blood_group,
            city,
            phone,
            str(last_donation)
        ))

        conn.commit()

        st.success("Donor Registered Successfully!")

# ---------------- SEARCH ----------------

elif menu == "Search Donor":

    st.header("Search Donors")

    blood = st.selectbox(
        "Blood Group",
        ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
    )

    city = st.text_input("City")

    if st.button("Search"):

        query = """
        SELECT * FROM donors
        WHERE blood_group=? AND city=?
        """

        df = pd.read_sql_query(
            query,
            conn,
            params=(blood, city)
        )

        if len(df) > 0:
            st.dataframe(df)
        else:
            st.warning("No donors found")

# ---------------- EMERGENCY ----------------

elif menu == "Emergency Request":

    st.header("Emergency Blood Request")

    patient = st.text_input("Patient Name")

    blood = st.selectbox(
        "Required Blood Group",
        ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
    )

    hospital = st.text_input("Hospital")

    contact = st.text_input("Contact Number")

    if st.button("Submit Request"):

        cursor.execute("""
        INSERT INTO requests
        (patient_name, blood_group, hospital, contact)
        VALUES (?, ?, ?, ?)
        """, (
            patient,
            blood,
            hospital,
            contact
        ))

        conn.commit()

        st.success("Emergency Request Submitted")

# ---------------- ELIGIBILITY ----------------

elif menu == "Eligibility Checker":

    st.header("Blood Donation Eligibility")

    age = st.number_input(
        "Age",
        min_value=1,
        max_value=100
    )

    weight = st.number_input(
        "Weight (kg)",
        min_value=1
    )

    days = st.number_input(
        "Days Since Last Donation",
        min_value=0
    )

    if st.button("Check Eligibility"):

        if age >= 18 and weight >= 50 and days >= 90:
            st.success("Eligible to Donate Blood")
        else:
            st.error("Not Eligible Yet")

# ---------------- ANALYTICS ----------------

elif menu == "Analytics":

    st.header("Analytics Dashboard")

    donor_df = pd.read_sql_query(
        "SELECT * FROM donors",
        conn
    )

    request_df = pd.read_sql_query(
        "SELECT * FROM requests",
        conn
    )

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Total Donors", len(donor_df))

    with col2:
        st.metric("Total Requests", len(request_df))

    if len(donor_df) > 0:

        st.subheader("Blood Group Distribution")

        bg_count = donor_df["blood_group"].value_counts()

        st.dataframe(bg_count)

        st.subheader("Registered Donors")

        st.dataframe(donor_df)

    if len(request_df) > 0:

        st.subheader("Emergency Requests")

        st.dataframe(request_df)