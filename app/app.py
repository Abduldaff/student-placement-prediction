
import streamlit as st
import pickle
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import base64
import numpy as np


st.set_page_config(
    page_title="AI Placement Prediction System",
    page_icon="🎓",
    layout="wide"
)


def local_css(file_name):
    with open(file_name) as f:
        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True
        )

local_css("style.css")


def get_base64(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

def set_background(png_file):

    bin_str = get_base64(png_file)

    page_bg_img = f"""
    <style>

    .stApp {{
        background-image: url("data:image/png;base64,{bin_str}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}

    </style>
    """

    st.markdown(page_bg_img, unsafe_allow_html=True)

set_background("background.png")


with open('../models/placement_model.pkl', 'rb') as file:
    model = pickle.load(file)


st.title("🎓 AI Student Placement Prediction System")

st.markdown("""
<h3 style='text-align:center;color:white;'>
Professional Machine Learning Dashboard for Placement Prediction
</h3>
""", unsafe_allow_html=True)


st.sidebar.title("📌 Navigation")

menu = st.sidebar.radio(
    "Select Option",
    [
        "🏠 Home",
        "🎯 Single Prediction",
        "📂 Bulk Prediction",
        "📈 Analytics Dashboard",
        "🕘 Prediction History"
    ]
)

if menu == "🏠 Home":

    st.header("🚀 Welcome Dashboard")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Accuracy", "79.25%")
    c2.metric("Algorithm", "Random Forest")
    c3.metric("Prediction Type", "Classification")
    c4.metric("Version", "6.0")

    st.markdown("---")

    st.subheader("✨ Features Included")

    features = [
        "✅ AI Placement Prediction",
        "✅ Career Recommendation",
        "✅ Interview Readiness Score",
        "✅ Student Ranking System",
        "✅ Bulk CSV Prediction",
        "✅ Interactive Charts",
        "✅ Feature Importance Graph",
        "✅ Prediction Suggestions",
        "✅ Placement Analytics Dashboard",
        "✅ Prediction History",
        "✅ Download Prediction Results",
        "✅ Premium UI Design"
    ]

    for feature in features:
        st.write(feature)


elif menu == "🎯 Single Prediction":

    st.header("🎯 Student Placement Prediction")

    col1, col2 = st.columns(2)

    with col1:

        student_id = st.number_input(
            "Student ID",
            min_value=1,
            step=1
        )

        cgpa = st.number_input(
            "CGPA",
            min_value=0.0,
            max_value=10.0,
            step=0.1
        )

        internships = st.number_input(
            "Internships",
            min_value=0,
            step=1
        )

        projects = st.number_input(
            "Projects",
            min_value=0,
            step=1
        )

        workshops = st.number_input(
            "Workshops/Certifications",
            min_value=0,
            step=1
        )

        aptitude = st.number_input(
            "Aptitude Score",
            min_value=0,
            max_value=100,
            step=1
        )

    with col2:

        softskills = st.number_input(
            "Soft Skills",
            min_value=0.0,
            max_value=5.0,
            step=0.1
        )

        extracurricular = st.selectbox(
            "Extracurricular Activities",
            ["No", "Yes"]
        )

        placement_training = st.selectbox(
            "Placement Training",
            ["No", "Yes"]
        )

        ssc_marks = st.number_input(
            "SSC Marks",
            min_value=0,
            max_value=100,
            step=1
        )

        hsc_marks = st.number_input(
            "HSC Marks",
            min_value=0,
            max_value=100,
            step=1
        )

    extracurricular_value = 1 if extracurricular == "Yes" else 0
    placement_training_value = 1 if placement_training == "Yes" else 0


    if st.button("🚀 Predict Placement"):

        input_data = pd.DataFrame([[
            student_id,
            cgpa,
            internships,
            projects,
            workshops,
            aptitude,
            softskills,
            extracurricular_value,
            placement_training_value,
            ssc_marks,
            hsc_marks
        ]], columns=[
            'StudentID',
            'CGPA',
            'Internships',
            'Projects',
            'Workshops/Certifications',
            'AptitudeTestScore',
            'SoftSkillsRating',
            'ExtracurricularActivities',
            'PlacementTraining',
            'SSC_Marks',
            'HSC_Marks'
        ])

        prediction = model.predict(input_data)

        probability = model.predict_proba(input_data)

        placement_probability = probability[0][1] * 100


        readiness = (
            (cgpa * 10) * 0.3 +
            aptitude * 0.3 +
            (projects * 10) * 0.15 +
            (internships * 10) * 0.15 +
            (softskills * 20) * 0.1
        )

        readiness = min(round(readiness, 2), 100)

        if placement_probability >= 85:
            rank = "🥇 GOLD"

        elif placement_probability >= 70:
            rank = "🥈 SILVER"

        elif placement_probability >= 50:
            rank = "🥉 BRONZE"

        else:
            rank = "🔴 NEEDS IMPROVEMENT"

        st.subheader("📊 Prediction Overview")

        m1, m2, m3 = st.columns(3)

        m1.metric(
            "Placement Probability",
            f"{placement_probability:.2f}%"
        )

        m2.metric(
            "Interview Readiness",
            f"{readiness}%"
        )

        m3.metric(
            "Student Rank",
            rank
        )


        if prediction[0] == 1:
            st.success("✅ Student is likely to be PLACED")
        else:
            st.error("❌ Student is NOT likely to be placed")

        st.subheader("💼 Career Recommendation")

        if cgpa >= 8 and aptitude >= 80:
            st.success(
                "Recommended Career: Data Scientist / AI Engineer"
            )

        elif projects >= 3:
            st.info(
                "Recommended Career: Software Developer"
            )

        elif softskills >= 4:
            st.warning(
                "Recommended Career: Business Analyst"
            )

        else:
            st.error(
                "Need More Skill Development"
            )


        history_data = pd.DataFrame([{
            "Timestamp": datetime.now(),
            "StudentID": student_id,
            "CGPA": cgpa,
            "Placement Probability": placement_probability,
            "Readiness": readiness,
            "Rank": rank
        }])

        try:

            old_data = pd.read_csv(
                "prediction_history.csv"
            )

            new_data = pd.concat(
                [old_data, history_data],
                ignore_index=True
            )

            new_data.to_csv(
                "prediction_history.csv",
                index=False
            )

        except:

            history_data.to_csv(
                "prediction_history.csv",
                index=False
            )


        tab1, tab2, tab3, tab4 = st.tabs([
            "📈 Analytics",
            "💡 Suggestions",
            "📊 Charts",
            "🧾 Summary"
        ])

      

        with tab1:

            st.subheader("📌 Placement Readiness")

            st.progress(int(placement_probability))

            if placement_probability >= 85:
                st.success("Excellent Placement Readiness")

            elif placement_probability >= 70:
                st.info("Good Placement Readiness")

            elif placement_probability >= 50:
                st.warning("Average Placement Readiness")

            else:
                st.error("Needs Improvement")


        with tab2:

            st.subheader("💡 Improvement Suggestions")

            suggestions = []

            if cgpa < 7:
                suggestions.append(
                    "Improve your CGPA above 7.0"
                )

            if internships < 2:
                suggestions.append(
                    "Gain internship experience"
                )

            if projects < 2:
                suggestions.append(
                    "Build more real-world projects"
                )

            if aptitude < 70:
                suggestions.append(
                    "Practice aptitude regularly"
                )

            if softskills < 3:
                suggestions.append(
                    "Improve communication skills"
                )

            if workshops < 2:
                suggestions.append(
                    "Complete more certifications"
                )

            if extracurricular == "No":
                suggestions.append(
                    "Participate in extracurricular activities"
                )

            if placement_training == "No":
                suggestions.append(
                    "Attend placement training programs"
                )

            if len(suggestions) == 0:
                st.success(
                    "Excellent profile! Keep maintaining your skills."
                )

            else:
                for suggestion in suggestions:
                    st.write(f"✔️ {suggestion}")

        with tab3:

            c1, c2 = st.columns(2)

            with c1:

                st.subheader("🥧 Placement Probability")

                labels = [
                    "Placed",
                    "Not Placed"
                ]

                sizes = [
                    placement_probability,
                    100 - placement_probability
                ]

                fig, ax = plt.subplots(figsize=(4, 4))

                ax.pie(
                    sizes,
                    labels=labels,
                    autopct='%1.1f%%',
                    startangle=90
                )

                st.pyplot(fig)

            with c2:

                st.subheader("📈 Feature Importance")

                features = [
                    'CGPA',
                    'Internships',
                    'Projects',
                    'Aptitude',
                    'Soft Skills'
                ]

                values = [35, 20, 15, 18, 12]

                fig2, ax2 = plt.subplots(figsize=(7, 5))

                ax2.barh(features, values)

                st.pyplot(fig2)



        with tab4:

            st.subheader("🧾 Student Summary")

            st.dataframe(input_data)


elif menu == "📂 Bulk Prediction":

    st.header("📂 Bulk CSV Prediction")

    uploaded_file = st.file_uploader(
        "Upload CSV File",
        type=["csv"]
    )

    if uploaded_file is not None:

        bulk_data = pd.read_csv(uploaded_file)

        st.subheader("📄 Uploaded Dataset")

        st.dataframe(bulk_data)

        if 'PlacementStatus' in bulk_data.columns:
            bulk_data = bulk_data.drop(
                'PlacementStatus',
                axis=1
            )

        bulk_data['ExtracurricularActivities'] = (
            bulk_data['ExtracurricularActivities']
            .map({'Yes': 1, 'No': 0})
        )

        bulk_data['PlacementTraining'] = (
            bulk_data['PlacementTraining']
            .map({'Yes': 1, 'No': 0})
        )

        predictions = model.predict(bulk_data)

        probabilities = model.predict_proba(
            bulk_data
        )

        bulk_data['Prediction'] = [
            "Placed" if p == 1 else "Not Placed"
            for p in predictions
        ]

        bulk_data['Placement Probability'] = [
            round(prob[1] * 100, 2)
            for prob in probabilities
        ]

        st.subheader("📊 Prediction Results")

        st.dataframe(bulk_data)


        placed_count = (
            bulk_data['Prediction'] == 'Placed'
        ).sum()

        not_placed_count = (
            bulk_data['Prediction'] == 'Not Placed'
        ).sum()

        m1, m2 = st.columns(2)

        m1.metric(
            "Placed Students",
            placed_count
        )

        m2.metric(
            "Not Placed Students",
            not_placed_count
        )

       

        st.subheader("📈 Placement Statistics")

        fig3, ax3 = plt.subplots(figsize=(6, 4))

        categories = [
            'Placed',
            'Not Placed'
        ]

        values = [
            placed_count,
            not_placed_count
        ]

        ax3.bar(categories, values)

        st.pyplot(fig3)


        csv = bulk_data.to_csv(
            index=False
        ).encode('utf-8')

        st.download_button(
            label="⬇ Download Prediction Results",
            data=csv,
            file_name='placement_predictions.csv',
            mime='text/csv'
        )


elif menu == "📈 Analytics Dashboard":

    st.header("📈 Analytics Dashboard")

    features = [
        "CGPA",
        "Internships",
        "Projects",
        "Aptitude",
        "Soft Skills"
    ]

    values = [35, 20, 15, 18, 12]

    fig4, ax4 = plt.subplots(figsize=(8, 5))

    ax4.bar(features, values)

    st.pyplot(fig4)

elif menu == "🕘 Prediction History":

    st.header("🕘 Prediction History")

    try:

        history = pd.read_csv(
            "prediction_history.csv"
        )

        st.dataframe(history)

    except:

        st.warning(
            "No prediction history found."
        )