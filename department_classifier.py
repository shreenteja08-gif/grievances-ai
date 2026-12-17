
import pandas as pd
import os
import joblib

from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

# Project paths
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "sample_petitions.csv"
MODEL_DIR = BASE_DIR / "models"
MODEL_PATH = MODEL_DIR / "department_model.pkl"

# Create model folder if it doesn't exist
MODEL_DIR.mkdir(exist_ok=True)

# Load dataset
print("Loading grievance dataset...")

df = pd.read_csv(DATA_PATH)

# Clean dataset
df = df.dropna(subset=["petition_text", "department"])

df["petition_text"] = df["petition_text"].astype(str).str.strip()
df["department"] = df["department"].astype(str).str.strip()

# Check dataset
if len(df) < 2:
    raise ValueError("Dataset needs at least 2 valid complaints.")

print("Total complaints:", len(df))
print("Departments:", df["department"].unique())

# Create AI classification pipeline
model = Pipeline([
    ("tfidf", TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2)
    )),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    ))
])

# Train model
print("\nTraining AI model...")

model.fit(
    df["petition_text"],
    df["department"]
)

# Save trained model
joblib.dump(model, MODEL_PATH)

print("AI model trained successfully!")
print("Model saved at:", MODEL_PATH)


# Function to predict department
def predict_department(complaint):

    prediction = model.predict([complaint])[0]

    probabilities = model.predict_proba([complaint])[0]

    confidence = max(probabilities) * 100

    return prediction, confidence


# Test the AI model
print("\nTesting GrievanceAI...")

test_complaints = [
    "There is no water supply in my area",
    "The road has many potholes",
    "Electricity is not available"
]

for complaint in test_complaints:

    department, confidence = predict_department(complaint)

    print("\nComplaint:", complaint)
    print("Predicted Department:", department)
    print("Model confidence:", round(confidence, 2), "%")

print("\nGrievanceAI Department Classifier is ready!")
