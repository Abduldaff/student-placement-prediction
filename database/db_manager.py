import sqlite3
import os
import pandas as pd

DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "placement.db"
)


def get_connection():
    return sqlite3.connect(DB_PATH)


def get_prediction_columns():
    conn = get_connection()
    cursor = conn.cursor()
    columns = [row[1] for row in cursor.execute("PRAGMA table_info(predictions);").fetchall()]
    conn.close()
    return columns


def add_column_if_missing(column_name, column_type="TEXT"):
    columns = get_prediction_columns()
    if column_name not in columns:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(f"ALTER TABLE predictions ADD COLUMN {column_name} {column_type}")
        conn.commit()
        conn.close()


def create_tables():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS predictions (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        timestamp TEXT,

        student_id INTEGER,

        username TEXT,

        student_name TEXT,

        desired_domain TEXT,

        cgpa REAL,

        internships INTEGER,

        projects INTEGER,

        workshops INTEGER,

        aptitude REAL,

        softskills REAL,

        resume_score REAL,

        extracurricular TEXT,

        placement_training TEXT,

        ssc_marks REAL,

        hsc_marks REAL,

        placement_probability REAL,

        prediction TEXT,

        rank TEXT

    )
    """)

    conn.commit()
    conn.close()

    add_column_if_missing("username", "TEXT")
    add_column_if_missing("student_name", "TEXT")
    add_column_if_missing("desired_domain", "TEXT")
    add_column_if_missing("workshops", "INTEGER")
    add_column_if_missing("extracurricular", "TEXT")
    add_column_if_missing("placement_training", "TEXT")
    add_column_if_missing("ssc_marks", "REAL")
    add_column_if_missing("hsc_marks", "REAL")


def insert_prediction_record(record):
    timestamp = record["Timestamp"].isoformat() if hasattr(record["Timestamp"], "isoformat") else str(record["Timestamp"])
    student_id = str(record["Student ID"])
    username = record.get("Username", "")
    student_name = record.get("Student Name", "")
    desired_domain = record.get("Desired Domain", "")
    cgpa = record["CGPA"]
    internships = record["Internships"]
    projects = record["Projects"]
    workshops = record.get("Workshops/Certifications", 0)
    aptitude_value = record["Aptitude"]
    softskills_value = record["Soft Skills"]
    resume_score = record["Resume Score"]
    extracurricular_value = record.get("Extracurricular Activities", "No")
    placement_training_value = record.get("Placement Training", "No")
    ssc_marks = record.get("SSC Marks", 0)
    hsc_marks = record.get("HSC Marks", 0)
    probability = record["Placement Probability"]
    prediction = record["Prediction"]
    rank = record.get("Rank", "")

    columns = get_prediction_columns()
    insert_cols = []
    values = []

    if "timestamp" in columns:
        insert_cols.append("timestamp")
        values.append(timestamp)
    if "student_id" in columns:
        insert_cols.append("student_id")
        values.append(student_id)
    if "username" in columns:
        insert_cols.append("username")
        values.append(username)
    if "student_name" in columns:
        insert_cols.append("student_name")
        values.append(student_name)
    if "desired_domain" in columns:
        insert_cols.append("desired_domain")
        values.append(desired_domain)
    if "cgpa" in columns:
        insert_cols.append("cgpa")
        values.append(cgpa)
    if "internships" in columns:
        insert_cols.append("internships")
        values.append(internships)
    if "projects" in columns:
        insert_cols.append("projects")
        values.append(projects)
    if "workshops" in columns:
        insert_cols.append("workshops")
        values.append(workshops)
    if "aptitude" in columns:
        insert_cols.append("aptitude")
        values.append(aptitude_value)
    elif "aptitude_score" in columns:
        insert_cols.append("aptitude_score")
        values.append(aptitude_value)
    if "softskills" in columns:
        insert_cols.append("softskills")
        values.append(softskills_value)
    elif "soft_skills" in columns:
        insert_cols.append("soft_skills")
        values.append(softskills_value)
    if "resume_score" in columns:
        insert_cols.append("resume_score")
        values.append(resume_score)
    if "extracurricular" in columns:
        insert_cols.append("extracurricular")
        values.append(extracurricular_value)
    if "placement_training" in columns:
        insert_cols.append("placement_training")
        values.append(placement_training_value)
    if "ssc_marks" in columns:
        insert_cols.append("ssc_marks")
        values.append(ssc_marks)
    if "hsc_marks" in columns:
        insert_cols.append("hsc_marks")
        values.append(hsc_marks)
    if "placement_probability" in columns:
        insert_cols.append("placement_probability")
        values.append(probability)
    elif "probability" in columns:
        insert_cols.append("probability")
        values.append(probability)
    if "prediction" in columns:
        insert_cols.append("prediction")
        values.append(prediction)
    if "rank" in columns:
        insert_cols.append("rank")
        values.append(rank)

    placeholders = ", ".join(["?" for _ in values])
    query = f"INSERT INTO predictions ({', '.join(insert_cols)}) VALUES ({placeholders})"

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(query, tuple(values))
    conn.commit()
    conn.close()


def delete_all_predictions():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM predictions")
    conn.commit()
    conn.close()


def fetch_all_predictions():
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT * FROM predictions ORDER BY id DESC",
        conn
    )
    conn.close()

    if not df.empty:
        df = df.rename(columns={
            "id": "ID",
            "timestamp": "Timestamp",
            "student_id": "Student ID",
            "username": "Username",
            "student_name": "Student Name",
            "desired_domain": "Desired Domain",
            "cgpa": "CGPA",
            "internships": "Internships",
            "projects": "Projects",
            "workshops": "Workshops/Certifications",
            "aptitude": "Aptitude",
            "aptitude_score": "Aptitude",
            "softskills": "Soft Skills",
            "soft_skills": "Soft Skills",
            "resume_score": "Resume Score",
            "extracurricular": "Extracurricular Activities",
            "placement_training": "Placement Training",
            "ssc_marks": "SSC Marks",
            "hsc_marks": "HSC Marks",
            "placement_probability": "Placement Probability",
            "probability": "Placement Probability",
            "prediction": "Prediction",
            "rank": "Rank"
        })

    return df
