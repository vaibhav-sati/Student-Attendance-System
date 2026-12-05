import streamlit as st
import pandas as pd
from datetime import date
from database import (
    init_db, add_student, get_students, delete_student,
    save_attendance, get_attendance, get_report, get_attendance_for_date
)

st.set_page_config(
    page_title="Student Attendance Management",
    page_icon="📚",
    layout="wide"
)

init_db()

st.title("Student Attendance Management System")
st.caption("Manage students, record daily attendance and view reports.")

menu = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Add Student", "Mark Attendance", "Students", "Attendance Records", "Reports"]
)

students = get_students()

if menu == "Dashboard":
    st.subheader("Dashboard")
    records = get_attendance()
    total_students = len(students)
    total_records = len(records)

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Students", total_students)
    col2.metric("Attendance Entries", total_records)

    today_records = get_attendance_for_date(str(date.today()))
    present_today = sum(1 for row in today_records if row[3] == "Present")
    col3.metric("Present Today", present_today)

    st.markdown("### Recent attendance")
    if records:
        df = pd.DataFrame(records, columns=["ID", "Roll Number", "Date", "Status"])
        st.dataframe(df.tail(10), use_container_width=True, hide_index=True)
    else:
        st.info("No attendance has been recorded yet.")

elif menu == "Add Student":
    st.subheader("Add a student")
    with st.form("add_student_form", clear_on_submit=True):
        name = st.text_input("Student name")
        roll = st.text_input("Roll number")
        course = st.text_input("Course / Branch")
        submitted = st.form_submit_button("Add student")

    if submitted:
        if not name.strip() or not roll.strip() or not course.strip():
            st.error("Please fill in all three fields.")
        else:
            success, message = add_student(name.strip(), roll.strip(), course.strip())
            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

elif menu == "Mark Attendance":
    st.subheader("Mark attendance")
    if not students:
        st.info("Add at least one student before marking attendance.")
    else:
        student_options = {
            f"{student[2]} — {student[1]}": student[2]
            for student in students
        }
        selected_label = st.selectbox("Select student", list(student_options.keys()))
        selected_roll = student_options[selected_label]
        attendance_date = st.date_input("Attendance date", value=date.today())
        status = st.radio("Status", ["Present", "Absent"], horizontal=True)

        if st.button("Save attendance", type="primary"):
            success, message = save_attendance(selected_roll, str(attendance_date), status)
            if success:
                st.success(message)
            else:
                st.warning(message)

elif menu == "Students":
    st.subheader("Student list")
    if not students:
        st.info("No students added yet.")
    else:
        df = pd.DataFrame(students, columns=["ID", "Name", "Roll Number", "Course"])
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.markdown("### Delete a student")
        labels = {f"{s[2]} — {s[1]}": s[2] for s in students}
        selected = st.selectbox("Choose student to delete", list(labels.keys()))
        if st.button("Delete selected student"):
            delete_student(labels[selected])
            st.success("Student and their attendance records deleted.")
            st.rerun()

elif menu == "Attendance Records":
    st.subheader("Attendance records")
    records = get_attendance()
    if records:
        df = pd.DataFrame(records, columns=["ID", "Roll Number", "Date", "Status"])
        search = st.text_input("Filter by roll number")
        if search.strip():
            df = df[df["Roll Number"].str.contains(search.strip(), case=False, na=False)]
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.download_button(
            "Download attendance CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="attendance_records.csv",
            mime="text/csv"
        )
    else:
        st.info("No attendance records found.")

elif menu == "Reports":
    st.subheader("Attendance report")
    report = get_report()
    if report:
        df = pd.DataFrame(
            report,
            columns=["Name", "Roll Number", "Course", "Total Classes", "Present", "Absent", "Attendance %"]
        )
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.bar_chart(df.set_index("Roll Number")["Attendance %"])
        st.download_button(
            "Download report CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="attendance_report.csv",
            mime="text/csv"
        )
    else:
        st.info("Add students and mark attendance to generate a report.")
