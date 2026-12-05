# Student Attendance Management System

A beginner-friendly B.Tech mini project built with Python, Streamlit and SQLite.

## Features
- Add students with name, roll number and course
- Prevent duplicate roll numbers
- Mark Present/Absent attendance by date
- Update an existing student's attendance if it is entered again for the same date
- View and filter attendance records
- Calculate student-wise attendance percentage
- Download attendance records and reports as CSV
- Delete a student and their related attendance records

## Run in GitHub Codespaces (Android tablet)

1. Upload these project files to a GitHub repository, keeping `app.py`, `database.py` and `requirements.txt` in the repository root.
2. Open the repository in GitHub Codespaces.
3. In the Codespaces terminal, run:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the app:

   ```bash
   streamlit run app.py --server.address 0.0.0.0
   ```

5. Open the **Ports** tab, find port `8501`, and choose **Open in Browser**.

## Database
SQLite creates `attendance.db` automatically the first time the app runs. Keep this file if you want to preserve your data.

## Notes
- Attendance is unique per student per date. Saving attendance again for the same student and date updates the status.
- This is a learning/demo project. Do not store sensitive personal information in a public repository.
