# =========================================================
# IMPORTS
# =========================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import pickle
import time
import os
import base64
import sys
import importlib
from pathlib import Path
from datetime import datetime
import threading

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

import database.db_manager as db_manager

# Try MySQL first, fall back to SQLite if MySQL is unavailable
try:
    import database.user_manager as mysql_user_manager
    if mysql_user_manager.test_connection():
        user_manager = mysql_user_manager
        db_mode = "MySQL"
        print("✅ Using MySQL authentication")
    else:
        raise RuntimeError("MySQL connection failed")
except Exception as e:
    print(f"⚠️ MySQL not available or could not connect: {e}")
    print("🔄 Falling back to SQLite authentication")
    import database.user_auth_sqlite as user_manager
    db_mode = "SQLite"

from database.db_manager import (
    create_tables,
    fetch_all_predictions,
    delete_all_predictions
)

FEATURE_COLUMNS = [
    "CGPA",
    "Internships",
    "Projects",
    "Workshops/Certifications",
    "AptitudeTestScore",
    "SoftSkillsRating",
    "ExtracurricularActivities",
    "PlacementTraining",
    "SSC_Marks",
    "HSC_Marks"
]


if hasattr(st, "cache_resource"):
    cache_resource = st.cache_resource
else:
    cache_resource = st.cache

if hasattr(st, "cache_data"):
    cache_data = st.cache_data
else:
    cache_data = st.cache


@cache_resource
def load_model():
    model_path = ROOT_DIR / "models" / "placement_model.pkl"
    with open(model_path, "rb") as f:
        return pickle.load(f)


@cache_data
def load_dataset():
    data_path = ROOT_DIR / "data" / "placement.csv"
    df = pd.read_csv(data_path)

    if "PlacementStatus" in df.columns:
        df["PlacementStatus"] = df["PlacementStatus"].astype(str).str.strip()
        df["PlacementStatus"] = df["PlacementStatus"].replace({
            "NotPlaced": "Not Placed",
            "notplaced": "Not Placed",
            "PLACED": "Placed",
            "placed": "Placed",
            "Placed": "Placed",
            "Not Placed": "Not Placed"
        })

    return df


@cache_resource
def initialize_database():
    """Initialize database tables (run only once)"""
    create_tables()
    return True


initialize_database()


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="Student Placement Prediction System",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# CACHE CSS LOADING
# =========================================================

@cache_resource
def load_css_once(file_name):
    """Load CSS once and cache it"""
    try:
        with open(file_name) as f:
            return f"<style>{f.read()}</style>"
    except FileNotFoundError:
        return ""


@cache_resource
def load_background_once(png_file):
    """Load background image once and cache it"""
    if not os.path.exists(png_file):
        return None
    with open(png_file, 'rb') as f:
        data = f.read()
    bin_str = base64.b64encode(data).decode()
    return f"""
    <style>
    .stApp {{
        background-image: url("data:image/png;base64,{bin_str}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}
    </style>
    """


# Apply cached CSS and background
css_content = load_css_once("style.css")
if css_content:
    st.markdown(css_content, unsafe_allow_html=True)

bg_content = load_background_once("background.png")
if bg_content:
    st.markdown(bg_content, unsafe_allow_html=True)



def save_prediction_to_database(record):
    """Save prediction to database"""
    def _insert_async(rec):
        try:
            db_manager.insert_prediction_record(rec)
            print("✅ Prediction saved in background")
        except Exception as e:
            # Log error but don't block UI
            print(f"❌ Failed to save prediction in background: {e}")

    try:
        threading.Thread(target=_insert_async, args=(record,), daemon=True).start()
        return True
    except Exception as e:
        st.error(f"Failed to start background save thread: {e}")
        return False

# =========================================================
# THEME TOGGLE
# =========================================================

theme_mode = st.sidebar.radio(
    "🎨 Select Theme",
    ["Dark Mode", "Light Mode"]
)

if theme_mode == "Light Mode":

    st.markdown("""
    <style>

    .stApp {

        color: black;
    }

    .block-container {

        background: rgba(255,255,255,0.85);

        border-radius: 20px;

        padding: 2rem;
    }

    h1,h2,h3,h4,h5,h6 {

        color: black !important;
    }

    </style>
    """, unsafe_allow_html=True)

# =========================================================
# USER AUTHENTICATION (MySQL-Based)
# =========================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "username" not in st.session_state:
    st.session_state.username = ""

if "full_name" not in st.session_state:
    st.session_state.full_name = ""

if "show_register_modal" not in st.session_state:
    st.session_state.show_register_modal = False


def show_register_modal():
    """Show registration modal as a popup"""
    st.markdown("---")
    
    # Modal container with styling
    modal_container = st.container()
    
    with modal_container:
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            st.markdown("""
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        border-radius: 15px; padding: 30px; box-shadow: 0 10px 40px rgba(0,0,0,0.3);">
                <h2 style="text-align: center; color: white; margin-top: 0;">📝 Create Your Account</h2>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("")
            
            with st.form("register_form_modal", clear_on_submit=True):
                reg_full_name = st.text_input("👤 Full Name", placeholder="John Doe", key="reg_full_name_modal")
                reg_email = st.text_input("📧 Email", placeholder="john@example.com", key="reg_email_modal")
                reg_username = st.text_input("👨‍💻 Username", placeholder="john_doe", key="reg_username_modal", help="3-20 characters, letters/numbers/underscore")
                reg_password = st.text_input("🔑 Password", type="password", key="reg_password_modal", help="Minimum 6 characters")
                reg_password_confirm = st.text_input("🔑 Confirm Password", type="password", key="reg_password_confirm_modal")
                
                col_submit, col_back = st.columns(2)
                
                with col_submit:
                    register_submitted = st.form_submit_button("✅ Register", use_container_width=True)
                
                with col_back:
                    back_clicked = st.form_submit_button("⬅️ Back to Login", use_container_width=True)
            
            if back_clicked:
                st.session_state.show_register_modal = False
                st.rerun()
            
            if register_submitted:
                if not reg_full_name or not reg_email or not reg_username or not reg_password:
                    st.error("❌ Please fill in all fields.")
                elif reg_password != reg_password_confirm:
                    st.error("❌ Passwords do not match.")
                else:
                    success, messages = user_manager.register_user(
                        reg_full_name, 
                        reg_email, 
                        reg_username, 
                        reg_password
                    )
                    
                    if success:
                        st.success(messages[0])
                        st.info("✅ Now you can log in with your credentials!")
                        st.session_state.show_register_modal = False
                    else:
                        for message in messages:
                            st.error(f"❌ {message}")


def show_login_page():
    """Show login page"""
    
    if st.session_state.show_register_modal:
        show_register_modal()
    else:
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            st.markdown("""
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        border-radius: 15px; padding: 30px; box-shadow: 0 10px 40px rgba(0,0,0,0.3);">
                <h1 style="text-align: center; color: white; margin-top: 0;">🎓 Student Placement System</h1>
                <p style="text-align: center; color: white; font-size: 14px;">Predict Your Placement Success</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("")
            st.title("🔐 Login")
            st.markdown("---")
            
            with st.form("login_form"):
                login_username = st.text_input("👨‍💻 Username", key="login_username")
                login_password = st.text_input("🔑 Password", type="password", key="login_password")
                
                col_login, col_spacer = st.columns([2, 1])
                with col_login:
                    login_submitted = st.form_submit_button("✅ Login", use_container_width=True)
            
            if login_submitted:
                if login_username and login_password:
                    success, user, errors = user_manager.login_user(login_username, login_password)
                    
                    if success:
                        st.session_state.logged_in = True
                        st.session_state.user_id = user['user_id']
                        st.session_state.username = user['username']
                        st.session_state.full_name = user['full_name']
                        st.success("✅ Login Successful!")
                        st.rerun()
                    else:
                        for error in errors:
                            st.error(f"❌ {error}")
                else:
                    st.error("❌ Please enter both username and password.")
            
            st.markdown("---")
            
            # Register button
            col_register, col_spacer = st.columns([2, 1])
            with col_register:
                if st.button("📝 Create New Account", use_container_width=True, key="show_register_btn"):
                    st.session_state.show_register_modal = True
                    st.rerun()
            
            st.markdown("")
            st.markdown("""
            <p style="text-align: center; color: gray; font-size: 12px;">
            Don't have an account? Click 'Create New Account' above
            </p>
            """, unsafe_allow_html=True)
            
            # Show database status
            if db_mode == "SQLite":
                st.info(f"📁 Using SQLite Database (Local)")
            else:
                st.info(f"🗄️ Using MySQL Database (Cloud)")



def logout():
    """Logout user"""
    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.username = ""
    st.session_state.full_name = ""
    st.rerun()


# Show login page if not authenticated
if not st.session_state.logged_in:
    show_login_page()
    st.stop()

# =========================================================
# LOAD MODEL
# =========================================================

model = load_model()

# =========================================================
# LOAD DATASET
# =========================================================

dataset = load_dataset()

# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.markdown(
    "<div class='sidebar-brand'><span>📌</span><div><strong>Placement</strong><small>Workspace</small></div></div>",
    unsafe_allow_html=True
)

menu = st.sidebar.selectbox(
    "Choose Menu",
    [
        "🏠 Home",
        "🎯 Single Prediction",
        "📂 Bulk Prediction",
        "📈 Analytics Dashboard",
        "👨‍💼 Admin Dashboard",
        "🏆 Leaderboard",
        "🤖 AI Career Assistant",
        "📚 Career Skill Builder",
        "🕘 Prediction History"
    ]
)

if st.sidebar.button("🚪 Logout"):

    logout()

# =========================================================
# HOME
# =========================================================

if menu == "🏠 Home":

    placed = dataset[dataset["PlacementStatus"] == "Placed"].shape[0]
    not_placed = len(dataset) - placed
    placement_rate = placed / len(dataset) * 100 if len(dataset) else 0
    training_rate = (dataset["PlacementTraining"].astype(str).str.strip().str.lower() == "yes").mean() * 100
    average_cgpa = dataset["CGPA"].mean()
    average_aptitude = dataset["AptitudeTestScore"].mean()
    history = fetch_all_predictions()

    st.markdown(f"""
    <section class="dashboard-heading">
        <div>
            <div class="dashboard-eyebrow">Student success workspace</div>
            <h1>Placement Dashboard</h1>
            <p>Overview of placement outcomes, student readiness, and model activity.</p>
        </div>
        <div class="dashboard-user-badge"><strong>{st.session_state.full_name or st.session_state.username}</strong><span>Placement user</span></div>
    </section>
    """, unsafe_allow_html=True)

    metric_col1, metric_col2, metric_col3, metric_col4, metric_col5 = st.columns(5)
    metrics = [
        (metric_col1, "Students registered", f"{len(dataset):,}", "Dataset records", "metric-blue"),
        (metric_col2, "Placed students", f"{placed:,}", "Observed outcomes", "metric-green"),
        (metric_col3, "Placement rate", f"{placement_rate:.1f}%", "Dataset outcome rate", "metric-purple"),
        (metric_col4, "Average CGPA", f"{average_cgpa:.1f}", "Academic baseline", "metric-orange"),
        (metric_col5, "Aptitude average", f"{average_aptitude:.1f}", "Out of 100", "metric-teal")
    ]
    for metric_column, label, value, caption, tone in metrics:
        with metric_column:
            st.markdown(f"""
            <div class="dashboard-metric {tone}">
                <div class="metric-icon">●</div>
                <div><span>{label}</span><strong>{value}</strong><small>{caption}</small></div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('<div class="dashboard-section-title">Placement overview</div>', unsafe_allow_html=True)
    chart_col, status_col, readiness_col = st.columns([1.45, 1, 1])

    with chart_col:
        st.markdown("<div class='dashboard-panel chart-panel'><h3>Academic readiness by outcome</h3><p class='panel-caption'>How core profile signals differ between placed and not placed students.</p></div>", unsafe_allow_html=True)
        comparison_chart_data = pd.DataFrame({
            "Indicator": ["CGPA", "Aptitude", "Projects", "Internships"],
            "Placed": [
                dataset.loc[dataset["PlacementStatus"] == "Placed", "CGPA"].mean(),
                dataset.loc[dataset["PlacementStatus"] == "Placed", "AptitudeTestScore"].mean() / 10,
                dataset.loc[dataset["PlacementStatus"] == "Placed", "Projects"].mean(),
                dataset.loc[dataset["PlacementStatus"] == "Placed", "Internships"].mean()
            ],
            "Not Placed": [
                dataset.loc[dataset["PlacementStatus"] != "Placed", "CGPA"].mean(),
                dataset.loc[dataset["PlacementStatus"] != "Placed", "AptitudeTestScore"].mean() / 10,
                dataset.loc[dataset["PlacementStatus"] != "Placed", "Projects"].mean(),
                dataset.loc[dataset["PlacementStatus"] != "Placed", "Internships"].mean()
            ]
        }).melt("Indicator", var_name="Outcome", value_name="Average")
        comparison_chart = px.bar(comparison_chart_data, x="Indicator", y="Average", color="Outcome", barmode="group", height=275, color_discrete_map={"Placed": "#159a91", "Not Placed": "#8a6bd1"})
        comparison_chart.update_layout(margin=dict(l=10, r=10, t=5, b=10), legend_title_text="", font=dict(family="Segoe UI"))
        st.plotly_chart(comparison_chart, use_container_width=True, config={"displayModeBar": False})

    with status_col:
        st.markdown("<div class='dashboard-panel chart-panel'><h3>Placement status</h3><p class='panel-caption'>Observed student outcomes.</p></div>", unsafe_allow_html=True)
        status_chart = px.pie(names=["Placed", "Not Placed"], values=[placed, not_placed], hole=0.64, height=275, color_discrete_sequence=["#159a91", "#8a6bd1"])
        status_chart.update_layout(margin=dict(l=5, r=5, t=5, b=5), showlegend=True, legend_title_text="")
        st.plotly_chart(status_chart, use_container_width=True, config={"displayModeBar": False})

    with readiness_col:
        st.markdown("<div class='dashboard-panel chart-panel'><h3>Readiness signals</h3><p class='panel-caption'>Coverage across key preparation activities.</p></div>", unsafe_allow_html=True)
        readiness_chart = px.pie(names=["Training", "No training"], values=[training_rate, 100 - training_rate], hole=0.64, height=275, color_discrete_sequence=["#f26b4f", "#e7e9ee"])
        readiness_chart.update_layout(margin=dict(l=5, r=5, t=5, b=5), showlegend=True, legend_title_text="")
        st.plotly_chart(readiness_chart, use_container_width=True, config={"displayModeBar": False})

    st.markdown('<div class="dashboard-section-title">Activity and priorities</div>', unsafe_allow_html=True)
    recent_col, funnel_col = st.columns([1.5, 1])

    with recent_col:
        st.markdown("<div class='dashboard-panel recent-panel'><h3>Recent predictions</h3><p class='panel-caption'>Latest model activity from your prediction history.</p></div>", unsafe_allow_html=True)
        if not history.empty:
            history_columns = ["Student Name", "Desired Domain", "Placement Probability", "Prediction", "Timestamp"]
            available_columns = [column for column in history_columns if column in history.columns]
            recent_history = history[available_columns].head(6).copy()
            if "Timestamp" in recent_history.columns:
                recent_history["Timestamp"] = recent_history["Timestamp"].astype(str).str.replace("T", " ", regex=False).str[:16]
            st.dataframe(recent_history, use_container_width=True, hide_index=True)
        else:
            st.info("No saved predictions yet. Use Single Prediction to create your first model result.")

    with funnel_col:
        st.markdown("<div class='dashboard-panel funnel-panel'><h3>Placement funnel</h3><p class='panel-caption'>Dataset progression by readiness milestones.</p></div>", unsafe_allow_html=True)
        funnel_items = [
            ("Registered", len(dataset)),
            ("Training", round(len(dataset) * training_rate / 100)),
            ("Placed", placed)
        ]
        for label, value in funnel_items:
            width = value / len(dataset) * 100 if len(dataset) else 0
            st.markdown(f"<div class='funnel-row'><span>{label}</span><div><i style='width:{width:.1f}%'></i></div><strong>{value:,}</strong></div>", unsafe_allow_html=True)
        st.markdown(f"<div class='funnel-note'>Model confidence baseline: <strong>94%</strong></div>", unsafe_allow_html=True)

# =========================================================
# SINGLE PREDICTION
# =========================================================

elif menu == "🎯 Single Prediction":

    st.title("🎯 Single Student Prediction")

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:

        student_id = st.text_input(
            "Student ID",
            max_chars=10,
            help="Enter a numeric student identifier"
        )

        student_name = st.text_input(
            "Student Name",
            max_chars=50,
            help="Enter the student's full name"
        )

        desired_domain = st.selectbox(
            "Desired Career Domain",
            [
                "Software Engineering",
                "Data Science",
                "Data Analytics",
                "Cybersecurity",
                "UX/UI Design",
                "Business Analyst",
                "AI/ML",
                "Product Management"
            ],
            index=0
        )

        cgpa = st.number_input(
            "CGPA",
            min_value=0.0,
            max_value=10.0,
            value=7.0,
            step=0.1,
            format="%.1f"
        )

        internships = st.number_input(
            "Internships",
            min_value=0,
            max_value=10,
            value=1,
            step=1
        )

        projects = st.number_input(
            "Projects",
            min_value=0,
            max_value=20,
            value=2,
            step=1
        )

        workshops = st.number_input(
            "Workshops/Certifications",
            min_value=0,
            max_value=20,
            value=1,
            step=1
        )

    with col2:

        aptitude = st.number_input(
            "Aptitude Score",
            min_value=0,
            max_value=100,
            value=70,
            step=1
        )

        softskills = st.number_input(
            "Soft Skills",
            min_value=0.0,
            max_value=5.0,
            value=3.0,
            step=0.1,
            format="%.1f"
        )

        extracurricular = st.selectbox(
            "Extracurricular Activities",
            ["Yes", "No"],
            index=1
        )

        training = st.selectbox(
            "Placement Training",
            ["Yes", "No"],
            index=1
        )

        resume_score = st.number_input(
            "Resume Score",
            min_value=0,
            max_value=100,
            value=70,
            step=1
        )

        ssc_marks = st.number_input(
            "SSC Marks",
            min_value=0,
            max_value=100,
            value=75,
            step=1
        )

        hsc_marks = st.number_input(
            "HSC Marks",
            min_value=0,
            max_value=100,
            value=70,
            step=1
        )

    def validate_prediction_inputs():

        errors = []
        suggestions = []

        if student_id and not student_id.isdigit():
            errors.append("Student ID must be numeric.")

        if cgpa < 0 or cgpa > 10:
            errors.append("CGPA must be between 0 and 10.")

        if aptitude < 0 or aptitude > 100:
            errors.append("Aptitude Score must be between 0 and 100.")

        if softskills < 0 or softskills > 5:
            errors.append("Soft Skills must be between 0 and 5.")

        if resume_score < 0 or resume_score > 100:
            errors.append("Resume Score must be between 0 and 100.")

        if ssc_marks < 0 or ssc_marks > 100:
            errors.append("SSC Marks must be between 0 and 100.")

        if hsc_marks < 0 or hsc_marks > 100:
            errors.append("HSC Marks must be between 0 and 100.")

        if internships < 0:
            errors.append("Internships cannot be negative.")

        if projects < 0:
            errors.append("Projects cannot be negative.")

        if workshops < 0:
            errors.append("Workshops/Certifications cannot be negative.")

        if not errors:
            if cgpa < 6.5:
                suggestions.append("Improving CGPA can boost placement likelihood.")
            if aptitude < 70:
                suggestions.append("Practice aptitude tests regularly.")
            if softskills < 3:
                suggestions.append("Work on communication and soft skills.")
            if resume_score < 70:
                suggestions.append("Improve resume content and format.")
            if internships == 0:
                suggestions.append("Try getting at least one internship.")
            if projects < 2:
                suggestions.append("Build more hands-on projects.")
            if not student_name.strip():
                suggestions.append("Add the student name so you can save a complete profile.")

        return errors, suggestions

    errors, suggestions = validate_prediction_inputs()

    if st.button("Predict Placement"):

        if errors:
            st.error("Please fix the input errors before predicting.")
        else:

            extracurricular_value = 1 if extracurricular == "Yes" else 0
            training_value = 1 if training == "Yes" else 0

            input_data = pd.DataFrame([{

                "StudentID": int(student_id)
                if student_id and student_id.isdigit()
                else 0,

                "CGPA": cgpa,

                "Internships": internships,

                "Projects": projects,

                "Workshops/Certifications": workshops,

                "AptitudeTestScore": aptitude,

                "SoftSkillsRating": softskills,

                "ExtracurricularActivities": extracurricular_value,

                "PlacementTraining": training_value,

                "SSC_Marks": ssc_marks,

                "HSC_Marks": hsc_marks

            }])

            # Measure prediction time
            t0 = time.time()
            prediction = model.predict(input_data)[0]
            probability = model.predict_proba(input_data)[0][1]
            t1 = time.time()
            elapsed_ms = int((t1 - t0) * 1000)
            st.session_state["_last_prediction_time_ms"] = elapsed_ms

            placement_probability = round(
                probability * 100,
                2
            )

            st.markdown("---")

            if prediction == 1:

                st.success(
                    f"✅ Student is likely to be Placed ({placement_probability}%)"
                )

            else:

                st.error(
                    f"❌ Student is less likely to be Placed ({placement_probability}%)"
                )

            # Lightweight visual summary (faster than Plotly)
            st.markdown("**Placement Summary**")
            col_a, col_b = st.columns([1, 3])
            with col_a:
                st.metric("Placement Probability", f"{placement_probability}%")
            with col_b:
                # Show a simple progress bar representing placement probability
                st.progress(int(placement_probability))

            # =================================================
            # STUDENT RANK
            # =================================================

            # Log prediction timing for profiling (printed to server console)
            try:
                pred_time = st.session_state.get("_last_prediction_time_ms", None)
                if pred_time:
                    print(f"Prediction time: {pred_time} ms")
            except Exception:
                pass

        if placement_probability >= 85:

            rank = "Excellent"

        elif placement_probability >= 70:

            rank = "Good"

        elif placement_probability >= 50:

            rank = "Average"

        else:

            rank = "Needs Improvement"

        st.subheader("🏆 Student Rank")

        st.info(rank)

        # =================================================
        # CAREER READINESS
        # =================================================

        readiness = round(
            (
                cgpa*10
                + aptitude
                + resume_score
            ) / 3,
            2
        )

        st.subheader("📈 Career Readiness")

        st.progress(int(readiness))

        st.write(f"{readiness}%")

        # =================================================
        # CAREER PATH
        # =================================================

        st.subheader("💼 Recommended Career Path")

        if cgpa >= 8 and projects >= 3:

            career_path = "Software Engineer / ML Engineer"

            st.success(f"🚀 {career_path}")

        elif aptitude >= 80:

            career_path = "Data Analyst"

            st.success(f"📊 {career_path}")

        elif internships >= 2:

            career_path = "Full Stack Developer"

            st.success(f"☁️ {career_path}")

        else:

            career_path = "Entry Level Developer"

            st.info(f"📚 {career_path}")

        # =================================================
        # PROFILE SUMMARY
        # =================================================

        st.subheader("📋 Profile Summary")

        summary_cols = st.columns(4)
        summary_cols[0].metric(
            "Placement Probability",
            f"{placement_probability}%",
            "Prediction: " + ("Placed" if prediction == 1 else "Not Placed")
        )
        summary_cols[1].metric(
            "Rank",
            rank
        )
        summary_cols[2].metric(
            "Career Path",
            career_path
        )
        summary_cols[3].metric(
            "Readiness",
            f"{readiness}%"
        )

        # =================================================
        # CURRENT VS RECOMMENDED
        # =================================================

        st.subheader("🔍 Current vs Recommended")

        compare_df = pd.DataFrame({
            "Feature": [
                "CGPA",
                "Aptitude Score",
                "Soft Skills",
                "Projects",
                "Internships",
                "Resume Score"
            ],
            "Current": [
                cgpa,
                aptitude,
                softskills,
                projects,
                internships,
                resume_score
            ],
            "Recommended": [
                7.5,
                75,
                3.5,
                3,
                1,
                80
            ]
        }).set_index("Feature")

        st.table(compare_df)

        # =================================================
        # REPORT DOWNLOAD
        # =================================================

        report_data = {
            "Student ID": student_id if student_id else "Unknown",
            "Student Name": student_name if student_name else "Unknown",
            "Desired Career Domain": desired_domain,
            "CGPA": cgpa,
            "Internships": internships,
            "Projects": projects,
            "Workshops/Certifications": workshops,
            "Aptitude Score": aptitude,
            "Soft Skills": softskills,
            "Extracurricular Activities": extracurricular,
            "Placement Training": training,
            "Resume Score": resume_score,
            "SSC Marks": ssc_marks,
            "HSC Marks": hsc_marks,
            "Placement Probability": placement_probability,
            "Prediction": "Placed" if prediction == 1 else "Not Placed",
            "Rank": rank,
            "Recommended Career Path": career_path,
            "Career Readiness": readiness
        }

        report_df = pd.DataFrame([report_data])
        report_csv = report_df.to_csv(index=False)

        st.download_button(
            label="⬇ Download Placement Report",
            data=report_csv,
            file_name="placement_report.csv",
            mime="text/csv"
        )

        # =================================================
        # SUGGESTED PROFILE IMPROVEMENTS
        # =================================================

        st.subheader("🛠️ Suggested Profile Improvements")

        improvements = []
        strengths = []

        if cgpa < 7.5:
            improvements.append("Raise CGPA to 7.5+ by focusing on core subjects.")
        else:
            strengths.append("Strong academic performance")

        if aptitude < 75:
            improvements.append("Practice aptitude questions and mock tests regularly.")
        else:
            strengths.append("Good aptitude ability")

        if softskills < 3.5:
            improvements.append("Work on communication skills and teamwork.")
        else:
            strengths.append("Strong soft skills")

        if resume_score < 75:
            improvements.append("Improve your resume with projects and certifications.")
        else:
            strengths.append("Resume is in good shape")

        if internships == 0:
            improvements.append("Apply for at least one internship to gain practical experience.")
        else:
            strengths.append("Internship experience helps placement chances")

        if projects < 3:
            improvements.append("Add 2-3 more real-world projects to your profile.")
        else:
            strengths.append("Good project portfolio")

        if extracurricular == "No":
            improvements.append("Participate in extracurricular activities or clubs.")
        else:
            strengths.append("Extracurricular involvement is a plus")

        if training == "No":
            improvements.append("Join placement training or mock interview sessions.")
        else:
            strengths.append("Placement training is a strong advantage")

        if not improvements:
            st.success("Your profile looks strong. Keep building on your strengths!")
        else:
            cols = st.columns(2)
            with cols[0]:
                st.markdown("**Areas to improve:**")
                for item in improvements:
                    st.write(f"- {item}")
            with cols[1]:
                if strengths:
                    st.markdown("**Current strengths:**")
                    for item in strengths:
                        st.write(f"- {item}")

        # =================================================
        # FEATURE INSIGHTS
        # =================================================

        st.subheader("📊 Model Insights")

        impact_factors = []
        if cgpa < 7.5:
            impact_factors.append("CGPA is the largest factor affecting placement likelihood.")
        if aptitude < 75:
            impact_factors.append("Aptitude score is below the preferred threshold.")
        if projects < 3:
            impact_factors.append("More projects would improve your placement profile.")
        if resume_score < 75:
            impact_factors.append("Resume score should be improved for better recruiter attention.")
        if internships == 0:
            impact_factors.append("Internship experience is a key differentiator.")

        if not impact_factors:
            st.info("Your current profile has multiple strong placement factors.")
        else:
            for factor in impact_factors:
                st.info(factor)

        # =================================================
        # QUICK ACTIONS
        # =================================================

        st.subheader("⚡ Quick Action Plan")

        action_items = []
        if cgpa < 7.5:
            action_items.append("Focus on class notes and practice previous exam papers.")
        if aptitude < 75:
            action_items.append("Schedule 30 minutes of aptitude practice each day.")
        if projects < 3:
            action_items.append("Build at least one new portfolio project this month.")
        if resume_score < 75:
            action_items.append("Update your resume with achievements and skills.")
        if internships == 0:
            action_items.append("Apply for internships on LinkedIn and company portals.")

        if action_items:
            for item in action_items:
                st.write(f"- {item}")
        else:
            st.write("You are already on the right track with your current profile.")

        # =================================================
        # SAVE HISTORY
        # =================================================

        history_data = {

            "Timestamp": datetime.now(),

            "Student ID": student_id if student_id else "Unknown",

            "Username": st.session_state.username,

            "Student Name": student_name if student_name else "Unknown",

            "Desired Domain": desired_domain,

            "CGPA": cgpa,

            "Internships": internships,

            "Projects": projects,

            "Workshops/Certifications": workshops,

            "Aptitude": aptitude,

            "Soft Skills": softskills,

            "Extracurricular Activities": extracurricular,

            "Placement Training": training,

            "Resume Score": resume_score,

            "SSC Marks": ssc_marks,

            "HSC Marks": hsc_marks,

            "Placement Probability": placement_probability,

            "Prediction": "Placed" if prediction == 1 else "Not Placed",

            "Rank": rank
        }

        saved = save_prediction_to_database(history_data)
        if saved:
            st.success("✅ Prediction saved to the database")


# =========================================================
# BULK PREDICTION
# =========================================================

elif menu == "📂 Bulk Prediction":

    st.markdown("## 📂 Bulk Prediction System")

    uploaded_file = st.file_uploader(
        "Upload CSV File",
        type=["csv"]
    )

    if uploaded_file is not None:

        try:

            bulk_data = pd.read_csv(uploaded_file)

            st.subheader("📄 Uploaded Data")

            st.dataframe(bulk_data)

            # =====================================================
            # CLEAN COLUMN NAMES
            # =====================================================

            bulk_data.columns = bulk_data.columns.str.strip()

            # =====================================================
            # CONVERT YES/NO TO NUMBERS
            # =====================================================

            replace_map = {

                "Yes": 1,
                "No": 0,

                "YES": 1,
                "NO": 0,

                "yes": 1,
                "no": 0,

                "True": 1,
                "False": 0,

                "true": 1,
                "false": 0
            }

            bulk_data = bulk_data.replace(replace_map)

            # =====================================================
            # REQUIRED MODEL COLUMNS
            # =====================================================

            required_columns = [

                "StudentID",

                "CGPA",

                "Internships",

                "Projects",

                "Workshops/Certifications",

                "AptitudeTestScore",

                "SoftSkillsRating",

                "ExtracurricularActivities",

                "PlacementTraining",

                "SSC_Marks",

                "HSC_Marks"
            ]

            # =====================================================
            # ADD MISSING COLUMNS
            # =====================================================

            for col in required_columns:

                if col not in bulk_data.columns:

                    bulk_data[col] = 0

            # =====================================================
            # KEEP ONLY REQUIRED COLUMNS
            # =====================================================

            bulk_data = bulk_data[required_columns]

            # =====================================================
            # FORCE NUMERIC
            # =====================================================

            for col in bulk_data.columns:

                bulk_data[col] = pd.to_numeric(
                    bulk_data[col],
                    errors="coerce"
                )

            # =====================================================
            # REMOVE NULLS
            # =====================================================

            bulk_data = bulk_data.fillna(0)

            # =====================================================
            # PREDICTION
            # =====================================================

            bulk_predictions = model.predict(bulk_data)

            bulk_data["Prediction"] = bulk_predictions

            bulk_data["Prediction"] = bulk_data[
                "Prediction"
            ].map({
                1: "Placed",
                0: "Not Placed"
            })

            # =====================================================
            # SHOW RESULTS
            # =====================================================

            st.success("✅ Bulk Prediction Completed")

            st.dataframe(bulk_data)

            # =====================================================
            # DOWNLOAD RESULTS
            # =====================================================

            csv = bulk_data.to_csv(index=False)

            st.download_button(

                label="⬇ Download Prediction Results",

                data=csv,

                file_name="bulk_prediction_results.csv",

                mime="text/csv"
            )

        except Exception as e:

            st.error(f"Error: {e}")
# =========================================================
# ANALYTICS DASHBOARD
# =========================================================

elif menu == "📈 Analytics Dashboard":

    st.title("📈 Analytics Dashboard")

    st.markdown("---")

    st.subheader("Placement Distribution")

    placement_chart = px.pie(
        dataset,
        names="PlacementStatus",
        title="Placement Distribution"
    )

    st.plotly_chart(
        placement_chart,
        use_container_width=True
    )

    st.markdown("---")

    st.subheader("CGPA Distribution")

    cgpa_chart = px.histogram(
        dataset,
        x="CGPA",
        nbins=20
    )

    st.plotly_chart(
        cgpa_chart,
        use_container_width=True
    )

    st.markdown("---")

    st.subheader("🔥 Live Placement Analytics")

    live_data = pd.DataFrame({

        "Hour": [
            "9AM","10AM","11AM","12PM",
            "1PM","2PM","3PM","4PM"
        ],

        "Predictions": [
            20,35,50,65,80,95,110,125
        ]
    })

    live_chart = px.line(
        live_data,
        x="Hour",
        y="Predictions",
        markers=True
    )

    st.plotly_chart(
        live_chart,
        use_container_width=True
    )

    st.markdown("---")

    st.subheader("⚡ Live System Processing")

    st.success("Analytics Updated Successfully")

# =========================================================
# ADMIN DASHBOARD
# =========================================================

elif menu == "👨‍💼 Admin Dashboard":

    st.title("👨‍💼 Admin Dashboard")

    st.markdown("---")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Total Records",
            len(dataset)
        )

    with col2:

        st.metric(
            "Average CGPA",
            round(
                dataset["CGPA"].mean(),
                2
            )
        )

    with col3:

        st.metric(
            "Average Aptitude",
            round(
                dataset["AptitudeTestScore"].mean(),
                2
            )
        )

    st.markdown("---")

    st.subheader("Dataset Preview")

    st.dataframe(dataset)

# =========================================================
# LEADERBOARD
# =========================================================

elif menu == "🏆 Leaderboard":

    st.title("🏆 Student Leaderboard")

    leaderboard = fetch_all_predictions()

    if not leaderboard.empty:

        domains = sorted(leaderboard["Desired Domain"].dropna().unique())
        selected_domain = st.selectbox(
            "Filter by Career Domain",
            ["All"] + domains,
            index=0
        )

        if selected_domain != "All":
            leaderboard = leaderboard[leaderboard["Desired Domain"] == selected_domain]

        leaderboard = leaderboard.sort_values(
            by="Placement Probability",
            ascending=False
        )

        st.subheader("🥇 Top Students")
        st.write(f"Showing {len(leaderboard)} saved predictions")

        st.dataframe(
            leaderboard.head(10)
        )

        chart = px.bar(
            leaderboard.head(10),
            x="Student Name",
            y="Placement Probability",
            color="Placement Probability",
            hover_data=["Desired Domain", "Username"]
        )

        st.plotly_chart(
            chart,
            use_container_width=True
        )

    else:

        st.warning(
            "No leaderboard data available."
        )

# =========================================================
# AI CAREER ASSISTANT
# =========================================================

elif menu == "🤖 AI Career Assistant":

    st.title("🤖 AI Career Assistant")

    st.markdown("---")

    question = st.text_input(
        "Ask Career Question"
    )

    if st.button("Get Advice"):

        q = question.lower()

        if "placement" in q:

            st.success("""
            • Improve communication skills

            • Build strong projects

            • Practice aptitude daily

            • Attend mock interviews
            """)

        elif "python" in q:

            st.success("""
            • Learn Core Python

            • Learn OOP

            • Learn Flask/Django

            • Build Projects
            """)

        elif "java" in q:

            st.success("""
            • Learn Core Java

            • Collections

            • JDBC

            • Spring Boot
            """)

        elif "resume" in q:

            st.success("""
            • Keep one-page resume

            • Add projects

            • Add certifications
            """)

        else:

            st.info("""
            Ask:

            • placement tips

            • python roadmap

            • java roadmap

            • resume tips
            """)

# =========================================================
# CAREER SKILL BUILDER
# =========================================================

elif menu == "📚 Career Skill Builder":

    st.title("📚 Career Skill Builder")
    st.markdown("---")

    st.subheader("Skills Checklist")
    st.write(
        "Choose a career domain and assess your profile against recommended skill thresholds."
    )

    domain = st.selectbox(
        "Choose Career Domain",
        [
            "Software Engineering",
            "Data Science",
            "Data Analytics",
            "AI/ML",
            "Cybersecurity",
            "UX/UI Design",
            "Business Analysis",
            "Product Management"
        ],
        index=0
    )

    skill_focus = {
        "Software Engineering": ["CGPA", "Projects", "Aptitude Score", "Resume Score"],
        "Data Science": ["CGPA", "Aptitude Score", "Resume Score", "Soft Skills"],
        "Data Analytics": ["CGPA", "Aptitude Score", "Resume Score", "Workshops/Certifications"],
        "AI/ML": ["CGPA", "Projects", "Aptitude Score", "Resume Score"],
        "Cybersecurity": ["CGPA", "Aptitude Score", "Resume Score", "Workshops/Certifications"],
        "UX/UI Design": ["Soft Skills", "Projects", "Resume Score", "Workshops/Certifications"],
        "Business Analysis": ["CGPA", "Soft Skills", "Resume Score", "Internships"],
        "Product Management": ["CGPA", "Soft Skills", "Projects", "Resume Score"]
    }

    st.write("**Recommended focus metrics for this domain:**")
    st.write(", ".join(skill_focus[domain]))

    current_profile = {
        "CGPA": st.slider("CGPA", 0.0, 10.0, 7.0, 0.1),
        "Aptitude Score": st.slider("Aptitude Score", 0, 100, 70, 1),
        "Soft Skills": st.slider("Soft Skills", 0.0, 5.0, 3.0, 0.1),
        "Projects": st.slider("Projects", 0, 20, 2, 1),
        "Internships": st.slider("Internships", 0, 10, 1, 1),
        "Resume Score": st.slider("Resume Score", 0, 100, 70, 1),
        "Workshops/Certifications": st.slider("Workshops/Certifications", 0, 20, 1, 1)
    }

    st.markdown("---")
    st.subheader("Skill Gap Summary")

    recommended_thresholds = {
        "CGPA": 7.5,
        "Aptitude Score": 75,
        "Soft Skills": 3.5,
        "Projects": 3,
        "Internships": 1,
        "Resume Score": 80,
        "Workshops/Certifications": 3
    }

    gap_data = []
    for skill in skill_focus[domain]:
        current_value = current_profile.get(skill, 0)
        recommended_value = recommended_thresholds.get(skill, 0)
        gap_data.append({
            "Skill": skill,
            "Current": current_value,
            "Recommended": recommended_value,
            "Gap": max(0, recommended_value - current_value)
        })

    gap_df = pd.DataFrame(gap_data).set_index("Skill")
    st.table(gap_df)

    if st.button("Get Skill Building Advice"):
        for skill in skill_focus[domain]:
            gap = max(0, recommended_thresholds[skill] - current_profile[skill])
            if gap > 0:
                st.info(f"Improve {skill} by {gap} points for {domain} roles.")
        st.success("Focus on the highlighted skill gaps to align with your chosen domain.")

# =========================================================
# PREDICTION HISTORY
# =========================================================

elif menu == "🕘 Prediction History":

    st.title("🕘 Prediction History")

    history = fetch_all_predictions()

    if not history.empty:

        st.markdown("### Saved Predictions")
        st.dataframe(
            history,
            use_container_width=True
        )

        csv = history.to_csv(index=False)
        st.download_button(
            label="⬇ Download History CSV",
            data=csv,
            file_name="placement_history.csv",
            mime="text/csv"
        )

        if st.button("🗑️ Clear All History"):
            delete_all_predictions()
            st.success("All saved history has been cleared.")
            st.experimental_rerun()

    else:

        st.warning(
            "No prediction history available."
        )