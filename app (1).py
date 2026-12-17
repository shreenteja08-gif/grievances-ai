
import streamlit as st
import pandas as pd
import joblib

from pathlib import Path
from urgency_detection import detect_urgency
from complaint_summarizer import summarize_complaint
from duplicate_detector import detect_duplicates

# Project paths
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "department_model.pkl"
DATA_PATH = BASE_DIR / "data" / "sample_petitions.csv"

# Page configuration

st.set_page_config(
    page_title="GrievanceAI",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
.stApp {
    background-color: #f4f7fb;
}

.main-header {
    background-color: #12345a;
    padding: 25px;
    border-radius: 12px;
    color: white;
    text-align: center;
}

.main-header h1 {
    color: white;
}

.stButton button {
    background-color: #12345a;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 10px 22px;
}

.stTextInput input, .stTextArea textarea {
    border-radius: 8px;
}

</style>
""", unsafe_allow_html=True)

# Load AI model
@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)

# Load dataset
@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)

# Website heading
st.title("🏛️ GrievanceAI")
st.subheader("Smart Government Grievance Management System")

st.write(
    "Submit your complaints and let AI assist "
    "with department classification and priority detection."
)

st.divider()

# Complaint submission
st.header("📝 Submit Your Complaint")

name = st.text_input("Citizen Name")

location = st.text_input("Your Location")

complaint = st.text_area(
    "Enter Your Complaint",
    height=150,
    placeholder="Describe your problem here..."
)

if st.button("Analyze Complaint", type="primary"):

    if not complaint.strip():
        st.warning("Please enter your complaint.")

    else:
        try:
            model = load_model()
            df = load_data()

            # Department prediction
            department = model.predict([complaint])[0]

            # Urgency detection
            priority, reason = detect_urgency(complaint)

            # Complaint summary
            summary = summarize_complaint(complaint)

            # Duplicate detection
            existing = df["petition_text"].dropna().astype(str).tolist()

            duplicates = detect_duplicates(
                complaint,
                existing
            )

            st.success("Complaint analysis completed!")

            st.subheader("📊 AI Analysis Results")

            col1, col2 = st.columns(2)

            with col1:
                st.metric("Predicted Department", department)

            with col2:
                st.metric("Priority Level", priority)

            st.subheader("📌 Complaint Summary")
            st.write(summary)

            st.subheader("⚠️ Priority Reason")
            st.write(reason)

            st.subheader("🔍 Similar Complaints")

            if duplicates:
                for item in duplicates:
                    st.write(item["complaint"])
                    st.write(
                        f"Similarity: {item['similarity']}%"
                    )
            else:
                st.write("No similar complaints detected.")

            st.info(
                "This is an AI-assisted prototype. "
                "Final department assignment and urgency "
                "should be verified by an authorized officer."
            )

        except FileNotFoundError:
            st.error(
                "Model or dataset file missing. "
                "Please check the models and data folders."
            )

        except Exception as e:
            st.error(f"Error: {e}")

st.divider()

st.caption("GrievanceAI | AI-Powered Public Grievance System")
