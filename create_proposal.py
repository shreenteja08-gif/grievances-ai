
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak,
    Table,
    TableStyle,
    KeepTogether
)
from reportlab.graphics.shapes import Drawing, Rect, String, Line
from reportlab.lib.colors import HexColor
import os

# PDF file location
OUTPUT_FILE = "../GrievanceAI_Hackathon_Proposal.pdf"

# Page setup
doc = SimpleDocTemplate(
    OUTPUT_FILE,
    pagesize=A4,
    rightMargin=45,
    leftMargin=45,
    topMargin=55,
    bottomMargin=50
)

# Theme colours
NAVY = HexColor("#142B4A")
TEAL = HexColor("#12AFA0")
LIGHT = HexColor("#EAF2F7")
WHITE = colors.white

styles = getSampleStyleSheet()

styles.add(ParagraphStyle(
    name="MainTitle",
    parent=styles["Title"],
    fontSize=27,
    leading=34,
    textColor=NAVY,
    alignment=TA_CENTER,
    spaceAfter=20
))

styles.add(ParagraphStyle(
    name="SectionHeading",
    parent=styles["Heading1"],
    fontSize=18,
    leading=23,
    textColor=NAVY,
    spaceAfter=12
))

styles.add(ParagraphStyle(
    name="SubHeading",
    parent=styles["Heading2"],
    fontSize=12,
    textColor=TEAL,
    spaceBefore=10,
    spaceAfter=6
))

styles.add(ParagraphStyle(
    name="BodyTextCustom",
    parent=styles["BodyText"],
    fontSize=9.5,
    leading=15,
    spaceAfter=8
))

story = []

# Add your proposal content below this line.

# Helper functions

def add_heading(text):
    story.append(Paragraph(text, styles["SectionHeading"]))

def add_subheading(text):
    story.append(Paragraph(text, styles["SubHeading"]))

def add_body(text):
    story.append(Paragraph(text, styles["BodyTextCustom"]))

def add_bullet(text):
    add_body("&#8226; " + text)

def add_table(data, widths):
    table = Table(data, colWidths=widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, 1), (-1, -1), LIGHT),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(table)
    story.append(Spacer(1, 15))


# PAGE 1 – COVER PAGE

story.append(Spacer(1, 90))
story.append(Paragraph(
    "GrievanceAI",
    styles["MainTitle"]
))
story.append(Paragraph(
    "AI-Powered Petition Triage Engine for Citizen Grievances",
    styles["SubHeading"]
))
story.append(Spacer(1, 30))

add_body(
    "<b>Hackathon:</b> HackNorth – Polar Edition"
)
add_body(
    "<b>Track:</b> Track 1 – AI & Machine Learning"
)
add_body(
    "<b>Problem:</b> 1.3 – Petition Triage Engine"
)
add_body(
    "<b>Technology:</b> Python, Streamlit and SQLite"
)

story.append(Spacer(1, 30))
add_heading("Submitted By")

add_body(
    "Aarthi A<br/>"
    "Lakshana S<br/>"
    "Sharmila R<br/>"
    "ShreeHarini E<br/>"
    "Tejahsree N"
)

story.append(PageBreak())


# PAGE 2 – EXECUTIVE SUMMARY

add_heading("1. Executive Summary")

add_body(
    "GrievanceAI is an AI-powered citizen grievance management "
    "solution designed to simplify the process of receiving, "
    "classifying and prioritizing public complaints."
)

add_body(
    "Citizens often face difficulties in identifying the correct "
    "department for their complaints. Manual grievance processing "
    "can also create delays in routing, prioritization and tracking."
)

add_body(
    "GrievanceAI proposes an intelligent petition triage system "
    "that uses Natural Language Processing (NLP) and machine "
    "learning techniques to support automated classification, "
    "urgency detection, summarization and duplicate identification."
)

add_subheading("Core Capabilities")

add_bullet("Automatic department classification.")
add_bullet("Critical, High, Medium and Low urgency identification.")
add_bullet("Explanation of detected urgency.")
add_bullet("Automatic complaint summarization.")
add_bullet("Semantic duplicate complaint detection.")
add_bullet("Citizen complaint submission and tracking.")
add_bullet("Officer dashboard for grievance management.")

add_subheading("Proposed Technology Stack")

add_table([
    ["Component", "Technology"],
    ["Programming Language", "Python"],
    ["Frontend", "Streamlit"],
    ["Database", "SQLite"],
    ["AI / ML", "NLP and Machine Learning"],
], [180, 270])

story.append(PageBreak())


# PAGE 3 – PROBLEM STATEMENT

add_heading("2. Problem Statement")

add_body(
    "Citizens submit complaints about essential public services "
    "such as water supply, roads, electricity, sanitation, health "
    "and public safety. However, complaints may be delayed when "
    "they are manually reviewed and forwarded to departments."
)

add_subheading("Major Challenges")

add_bullet(
    "<b>Department Identification:</b> Citizens may not know "
    "which department is responsible for their issue."
)
add_bullet(
    "<b>Manual Processing:</b> Reviewing large numbers of "
    "complaints requires administrative effort."
)
add_bullet(
    "<b>Urgency Identification:</b> Important complaints may "
    "need faster attention than routine issues."
)
add_bullet(
    "<b>Duplicate Complaints:</b> Similar complaints from "
    "different citizens may be submitted repeatedly."
)
add_bullet(
    "<b>Lack of Tracking:</b> Citizens need a convenient way "
    "to check the progress of their complaints."
)

add_subheading("Problem Impact")

add_body(
    "These challenges can affect complaint handling efficiency, "
    "department coordination and transparency. An intelligent "
    "triage system can support more organized grievance processing."
)

story.append(PageBreak())


# PAGE 4 – PROPOSED SOLUTION

add_heading("3. Proposed Solution")

add_body(
    "GrievanceAI introduces a centralized web-based platform "
    "that assists citizens and public officers in managing "
    "grievances through AI-supported processing."
)

add_subheading("How the System Works")

add_bullet(
    "Citizens enter their complaints through the web interface."
)
add_bullet(
    "The NLP module processes the submitted complaint text."
)
add_bullet(
    "The classification model predicts the appropriate department."
)
add_bullet(
    "The urgency module identifies the priority level and reason."
)
add_bullet(
    "The summarization module generates a short complaint summary."
)
add_bullet(
    "Semantic matching identifies potentially similar complaints."
)
add_bullet(
    "Complaint details are stored in the SQLite database."
)
add_bullet(
    "Officers can review and manage complaints through a dashboard."
)

add_subheading("Supported Departments")

add_table([
    ["Department", "Example Issue"],
    ["Water", "Water supply problems"],
    ["Roads", "Road damage and potholes"],
    ["Electricity", "Power interruptions"],
    ["Sanitation", "Waste collection and drainage"],
    ["Health", "Public healthcare facilities"],
    ["Police", "Public safety complaints"],
], [140, 310])

story.append(PageBreak())

# PAGE 5 – SYSTEM ARCHITECTURE

add_heading("4. System Architecture")

add_body(
    "GrievanceAI follows a modular architecture that connects "
    "the user interface, AI processing modules and database."
)

add_subheading("Architecture Components")

add_table([
    ["Layer", "Responsibility"],
    ["Presentation Layer", "Citizen and officer interface"],
    ["Processing Layer", "Complaint text preprocessing"],
    ["ML Layer", "Department classification"],
    ["Priority Layer", "Urgency detection and explanation"],
    ["NLP Layer", "Summarization and similarity matching"],
    ["Data Layer", "Complaint storage using SQLite"],
], [140, 310])

add_subheading("Processing Flow")

add_body(
    "<b>Citizen Input</b> → <b>Text Preprocessing</b> → "
    "<b>AI Classification</b> → <b>Priority Detection</b> → "
    "<b>Database Storage</b> → <b>Officer Dashboard</b>"
)

add_body(
    "Each module performs a separate function, making the "
    "application easier to maintain, test and improve."
)

story.append(PageBreak())


# PAGE 6 – TECHNOLOGY STACK

add_heading("5. Technology Stack")

add_body(
    "The proposed solution uses Python-based technologies "
    "to build an accessible and modular AI-powered application."
)

add_table([
    ["Technology", "Purpose"],
    ["Python", "Core application development"],
    ["Streamlit", "Web application interface"],
    ["Pandas", "Dataset processing"],
    ["Scikit-learn", "Machine learning classification"],
    ["NLTK", "Text preprocessing"],
    ["SQLite", "Database management"],
    ["ReportLab", "PDF document generation"],
], [145, 305])

add_subheading("Machine Learning Approach")

add_body(
    "A supervised machine learning model can be trained using "
    "labelled complaint data. TF-IDF can convert complaint text "
    "into numerical features, while a classification algorithm "
    "such as Logistic Regression can predict the department."
)

add_subheading("Natural Language Processing")

add_bullet("Text cleaning and normalization.")
add_bullet("Tokenization and stop-word removal.")
add_bullet("Feature extraction using TF-IDF.")
add_bullet("Text similarity analysis.")

story.append(PageBreak())


# PAGE 7 – AI AND ML MODULES

add_heading("6. AI and Machine Learning Modules")

add_subheading("1. Department Classification")

add_body(
    "The classification model analyzes complaint descriptions "
    "and predicts the relevant department, such as Water, Roads, "
    "Electricity, Sanitation, Health or Police."
)

add_subheading("2. Urgency Detection")

add_body(
    "The urgency module identifies complaints that may require "
    "faster attention. It can use predefined rules and complaint "
    "features to suggest a priority level."
)

add_subheading("3. Urgency Explanation")

add_body(
    "The system provides a short explanation for the suggested "
    "priority so that officers can understand why a complaint "
    "has been flagged."
)

add_subheading("4. Complaint Summarization")

add_body(
    "The summarization module generates a concise representation "
    "of lengthy complaints to support faster review."
)

add_subheading("5. Duplicate Detection")

add_body(
    "Text similarity techniques compare new complaints with "
    "existing records and identify potentially similar submissions."
)

add_subheading("Human Review")

add_body(
    "AI predictions are decision-support suggestions. Officers "
    "should review important classifications and urgency levels "
    "before taking administrative action."
)

story.append(PageBreak())


# PAGE 8 – DATABASE DESIGN

add_heading("7. Database Design and Data Management")

add_body(
    "SQLite is proposed as the initial database because it is "
    "lightweight and suitable for a prototype application."
)

add_subheading("Complaint Table")

add_table([
    ["Field", "Description"],
    ["complaint_id", "Unique complaint identifier"],
    ["citizen_name", "Citizen name"],
    ["complaint_text", "Original complaint"],
    ["department", "Predicted department"],
    ["priority", "Suggested urgency level"],
    ["summary", "Generated complaint summary"],
    ["status", "Current complaint status"],
    ["created_at", "Submission date and time"],
], [145, 305])

add_subheading("Data Management")

add_bullet("Store complaint records systematically.")
add_bullet("Maintain complaint status and timestamps.")
add_bullet("Support searching and filtering records.")
add_bullet("Restrict sensitive information to authorized users.")
add_bullet("Maintain backups and access controls.")

add_body(
    "The prototype will use structured records to support "
    "efficient retrieval, monitoring and future integration "
    "with larger database systems."
)

story.append(PageBreak())

# PAGE 5 – SYSTEM ARCHITECTURE

add_heading("4. System Architecture")

add_body(
    "GrievanceAI follows a modular architecture that connects "
    "the user interface, AI processing modules and database."
)

add_subheading("Architecture Components")

add_table([
    ["Layer", "Responsibility"],
    ["Presentation Layer", "Citizen and officer interface"],
    ["Processing Layer", "Complaint text preprocessing"],
    ["ML Layer", "Department classification"],
    ["Priority Layer", "Urgency detection and explanation"],
    ["NLP Layer", "Summarization and similarity matching"],
    ["Data Layer", "Complaint storage using SQLite"],
], [140, 310])

add_subheading("Processing Flow")

add_body(
    "<b>Citizen Input</b> → <b>Text Preprocessing</b> → "
    "<b>AI Classification</b> → <b>Priority Detection</b> → "
    "<b>Database Storage</b> → <b>Officer Dashboard</b>"
)

add_body(
    "Each module performs a separate function, making the "
    "application easier to maintain, test and improve."
)

story.append(PageBreak())


# PAGE 6 – TECHNOLOGY STACK

add_heading("5. Technology Stack")

add_body(
    "The proposed solution uses Python-based technologies "
    "to build an accessible and modular AI-powered application."
)

add_table([
    ["Technology", "Purpose"],
    ["Python", "Core application development"],
    ["Streamlit", "Web application interface"],
    ["Pandas", "Dataset processing"],
    ["Scikit-learn", "Machine learning classification"],
    ["NLTK", "Text preprocessing"],
    ["SQLite", "Database management"],
    ["ReportLab", "PDF document generation"],
], [145, 305])

add_subheading("Machine Learning Approach")

add_body(
    "A supervised machine learning model can be trained using "
    "labelled complaint data. TF-IDF can convert complaint text "
    "into numerical features, while a classification algorithm "
    "such as Logistic Regression can predict the department."
)

add_subheading("Natural Language Processing")

add_bullet("Text cleaning and normalization.")
add_bullet("Tokenization and stop-word removal.")
add_bullet("Feature extraction using TF-IDF.")
add_bullet("Text similarity analysis.")

story.append(PageBreak())


# PAGE 7 – AI AND ML MODULES

add_heading("6. AI and Machine Learning Modules")

add_subheading("1. Department Classification")

add_body(
    "The classification model analyzes complaint descriptions "
    "and predicts the relevant department, such as Water, Roads, "
    "Electricity, Sanitation, Health or Police."
)

add_subheading("2. Urgency Detection")

add_body(
    "The urgency module identifies complaints that may require "
    "faster attention. It can use predefined rules and complaint "
    "features to suggest a priority level."
)

add_subheading("3. Urgency Explanation")

add_body(
    "The system provides a short explanation for the suggested "
    "priority so that officers can understand why a complaint "
    "has been flagged."
)

add_subheading("4. Complaint Summarization")

add_body(
    "The summarization module generates a concise representation "
    "of lengthy complaints to support faster review."
)

add_subheading("5. Duplicate Detection")

add_body(
    "Text similarity techniques compare new complaints with "
    "existing records and identify potentially similar submissions."
)

add_subheading("Human Review")

add_body(
    "AI predictions are decision-support suggestions. Officers "
    "should review important classifications and urgency levels "
    "before taking administrative action."
)

story.append(PageBreak())


# PAGE 8 – DATABASE DESIGN

add_heading("7. Database Design and Data Management")

add_body(
    "SQLite is proposed as the initial database because it is "
    "lightweight and suitable for a prototype application."
)

add_subheading("Complaint Table")

add_table([
    ["Field", "Description"],
    ["complaint_id", "Unique complaint identifier"],
    ["citizen_name", "Citizen name"],
    ["complaint_text", "Original complaint"],
    ["department", "Predicted department"],
    ["priority", "Suggested urgency level"],
    ["summary", "Generated complaint summary"],
    ["status", "Current complaint status"],
    ["created_at", "Submission date and time"],
], [145, 305])

add_subheading("Data Management")

add_bullet("Store complaint records systematically.")
add_bullet("Maintain complaint status and timestamps.")
add_bullet("Support searching and filtering records.")
add_bullet("Restrict sensitive information to authorized users.")
add_bullet("Maintain backups and access controls.")

add_body(
    "The prototype will use structured records to support "
    "efficient retrieval, monitoring and future integration "
    "with larger database systems."
)

story.append(PageBreak())

# PAGE 5 – SYSTEM ARCHITECTURE

add_heading("4. System Architecture")

add_body(
    "GrievanceAI follows a modular architecture that connects "
    "the user interface, AI processing modules and database."
)

add_subheading("Architecture Components")

add_table([
    ["Layer", "Responsibility"],
    ["Presentation Layer", "Citizen and officer interface"],
    ["Processing Layer", "Complaint text preprocessing"],
    ["ML Layer", "Department classification"],
    ["Priority Layer", "Urgency detection and explanation"],
    ["NLP Layer", "Summarization and similarity matching"],
    ["Data Layer", "Complaint storage using SQLite"],
], [140, 310])

add_subheading("Processing Flow")

add_body(
    "<b>Citizen Input</b> → <b>Text Preprocessing</b> → "
    "<b>AI Classification</b> → <b>Priority Detection</b> → "
    "<b>Database Storage</b> → <b>Officer Dashboard</b>"
)

add_body(
    "Each module performs a separate function, making the "
    "application easier to maintain, test and improve."
)

story.append(PageBreak())


# PAGE 6 – TECHNOLOGY STACK

add_heading("5. Technology Stack")

add_body(
    "The proposed solution uses Python-based technologies "
    "to build an accessible and modular AI-powered application."
)

add_table([
    ["Technology", "Purpose"],
    ["Python", "Core application development"],
    ["Streamlit", "Web application interface"],
    ["Pandas", "Dataset processing"],
    ["Scikit-learn", "Machine learning classification"],
    ["NLTK", "Text preprocessing"],
    ["SQLite", "Database management"],
    ["ReportLab", "PDF document generation"],
], [145, 305])

add_subheading("Machine Learning Approach")

add_body(
    "A supervised machine learning model can be trained using "
    "labelled complaint data. TF-IDF can convert complaint text "
    "into numerical features, while a classification algorithm "
    "such as Logistic Regression can predict the department."
)

add_subheading("Natural Language Processing")

add_bullet("Text cleaning and normalization.")
add_bullet("Tokenization and stop-word removal.")
add_bullet("Feature extraction using TF-IDF.")
add_bullet("Text similarity analysis.")

story.append(PageBreak())


# PAGE 7 – AI AND ML MODULES

add_heading("6. AI and Machine Learning Modules")

add_subheading("1. Department Classification")

add_body(
    "The classification model analyzes complaint descriptions "
    "and predicts the relevant department, such as Water, Roads, "
    "Electricity, Sanitation, Health or Police."
)

add_subheading("2. Urgency Detection")

add_body(
    "The urgency module identifies complaints that may require "
    "faster attention. It can use predefined rules and complaint "
    "features to suggest a priority level."
)

add_subheading("3. Urgency Explanation")

add_body(
    "The system provides a short explanation for the suggested "
    "priority so that officers can understand why a complaint "
    "has been flagged."
)

add_subheading("4. Complaint Summarization")

add_body(
    "The summarization module generates a concise representation "
    "of lengthy complaints to support faster review."
)

add_subheading("5. Duplicate Detection")

add_body(
    "Text similarity techniques compare new complaints with "
    "existing records and identify potentially similar submissions."
)

add_subheading("Human Review")

add_body(
    "AI predictions are decision-support suggestions. Officers "
    "should review important classifications and urgency levels "
    "before taking administrative action."
)

story.append(PageBreak())


# PAGE 8 – DATABASE DESIGN

add_heading("7. Database Design and Data Management")

add_body(
    "SQLite is proposed as the initial database because it is "
    "lightweight and suitable for a prototype application."
)

add_subheading("Complaint Table")

add_table([
    ["Field", "Description"],
    ["complaint_id", "Unique complaint identifier"],
    ["citizen_name", "Citizen name"],
    ["complaint_text", "Original complaint"],
    ["department", "Predicted department"],
    ["priority", "Suggested urgency level"],
    ["summary", "Generated complaint summary"],
    ["status", "Current complaint status"],
    ["created_at", "Submission date and time"],
], [145, 305])

add_subheading("Data Management")

add_bullet("Store complaint records systematically.")
add_bullet("Maintain complaint status and timestamps.")
add_bullet("Support searching and filtering records.")
add_bullet("Restrict sensitive information to authorized users.")
add_bullet("Maintain backups and access controls.")

add_body(
    "The prototype will use structured records to support "
    "efficient retrieval, monitoring and future integration "
    "with larger database systems."
)

story.append(PageBreak())

# PAGE 5 – SYSTEM ARCHITECTURE

add_heading("4. System Architecture")

add_body(
    "GrievanceAI follows a modular architecture that connects "
    "the user interface, AI processing modules and database."
)

add_subheading("Architecture Components")

add_table([
    ["Layer", "Responsibility"],
    ["Presentation Layer", "Citizen and officer interface"],
    ["Processing Layer", "Complaint text preprocessing"],
    ["ML Layer", "Department classification"],
    ["Priority Layer", "Urgency detection and explanation"],
    ["NLP Layer", "Summarization and similarity matching"],
    ["Data Layer", "Complaint storage using SQLite"],
], [140, 310])

add_subheading("Processing Flow")

add_body(
    "<b>Citizen Input</b> → <b>Text Preprocessing</b> → "
    "<b>AI Classification</b> → <b>Priority Detection</b> → "
    "<b>Database Storage</b> → <b>Officer Dashboard</b>"
)

add_body(
    "Each module performs a separate function, making the "
    "application easier to maintain, test and improve."
)

story.append(PageBreak())


# PAGE 6 – TECHNOLOGY STACK

add_heading("5. Technology Stack")

add_body(
    "The proposed solution uses Python-based technologies "
    "to build an accessible and modular AI-powered application."
)

add_table([
    ["Technology", "Purpose"],
    ["Python", "Core application development"],
    ["Streamlit", "Web application interface"],
    ["Pandas", "Dataset processing"],
    ["Scikit-learn", "Machine learning classification"],
    ["NLTK", "Text preprocessing"],
    ["SQLite", "Database management"],
    ["ReportLab", "PDF document generation"],
], [145, 305])

add_subheading("Machine Learning Approach")

add_body(
    "A supervised machine learning model can be trained using "
    "labelled complaint data. TF-IDF can convert complaint text "
    "into numerical features, while a classification algorithm "
    "such as Logistic Regression can predict the department."
)

add_subheading("Natural Language Processing")

add_bullet("Text cleaning and normalization.")
add_bullet("Tokenization and stop-word removal.")
add_bullet("Feature extraction using TF-IDF.")
add_bullet("Text similarity analysis.")

story.append(PageBreak())


# PAGE 7 – AI AND ML MODULES

add_heading("6. AI and Machine Learning Modules")

add_subheading("1. Department Classification")

add_body(
    "The classification model analyzes complaint descriptions "
    "and predicts the relevant department, such as Water, Roads, "
    "Electricity, Sanitation, Health or Police."
)

add_subheading("2. Urgency Detection")

add_body(
    "The urgency module identifies complaints that may require "
    "faster attention. It can use predefined rules and complaint "
    "features to suggest a priority level."
)

add_subheading("3. Urgency Explanation")

add_body(
    "The system provides a short explanation for the suggested "
    "priority so that officers can understand why a complaint "
    "has been flagged."
)

add_subheading("4. Complaint Summarization")

add_body(
    "The summarization module generates a concise representation "
    "of lengthy complaints to support faster review."
)

add_subheading("5. Duplicate Detection")

add_body(
    "Text similarity techniques compare new complaints with "
    "existing records and identify potentially similar submissions."
)

add_subheading("Human Review")

add_body(
    "AI predictions are decision-support suggestions. Officers "
    "should review important classifications and urgency levels "
    "before taking administrative action."
)

story.append(PageBreak())


# PAGE 8 – DATABASE DESIGN

add_heading("7. Database Design and Data Management")

add_body(
    "SQLite is proposed as the initial database because it is "
    "lightweight and suitable for a prototype application."
)

add_subheading("Complaint Table")

add_table([
    ["Field", "Description"],
    ["complaint_id", "Unique complaint identifier"],
    ["citizen_name", "Citizen name"],
    ["complaint_text", "Original complaint"],
    ["department", "Predicted department"],
    ["priority", "Suggested urgency level"],
    ["summary", "Generated complaint summary"],
    ["status", "Current complaint status"],
    ["created_at", "Submission date and time"],
], [145, 305])

add_subheading("Data Management")

add_bullet("Store complaint records systematically.")
add_bullet("Maintain complaint status and timestamps.")
add_bullet("Support searching and filtering records.")
add_bullet("Restrict sensitive information to authorized users.")
add_bullet("Maintain backups and access controls.")

add_body(
    "The prototype will use structured records to support "
    "efficient retrieval, monitoring and future integration "
    "with larger database systems."
)

story.append(PageBreak())

# PAGE 9 – WEBSITE FUNCTIONALITY

add_heading("8. Website Functionality")

add_body(
    "GrievanceAI provides a simple web interface for citizens "
    "and administrative officers."
)

add_subheading("Citizen Portal")

add_bullet("Submit a new grievance.")
add_bullet("Enter complaint details and description.")
add_bullet("View suggested department and priority.")
add_bullet("Track complaint status using complaint ID.")

add_subheading("Officer Dashboard")

add_bullet("View submitted complaints.")
add_bullet("Filter complaints by department and priority.")
add_bullet("Review AI-generated summaries.")
add_bullet("Update complaint processing status.")
add_bullet("Review similar complaints.")

add_subheading("Proposed Complaint Status")

add_table([
    ["Status", "Meaning"],
    ["Submitted", "Complaint received"],
    ["Under Review", "Officer is reviewing"],
    ["In Progress", "Action is being taken"],
    ["Resolved", "Complaint has been addressed"],
], [140, 310])

story.append(PageBreak())


# PAGE 10 – INNOVATION AND IMPACT

add_heading("9. Innovation and Expected Impact")

add_subheading("Innovative Features")

add_bullet(
    "Combines department classification and urgency detection "
    "in a single grievance platform."
)
add_bullet(
    "Provides explanations alongside AI-generated priority suggestions."
)
add_bullet(
    "Uses semantic similarity to identify potentially duplicate complaints."
)
add_bullet(
    "Combines complaint summarization with officer dashboard functionality."
)
add_bullet(
    "Provides a centralized interface for grievance monitoring."
)

add_subheading("Expected Benefits")

add_table([
    ["Beneficiary", "Expected Benefit"],
    ["Citizens", "Simpler complaint submission and tracking"],
    ["Officers", "Organized complaint review"],
    ["Departments", "Improved complaint routing"],
    ["Administration", "Better grievance monitoring"],
], [130, 320])

add_body(
    "The system aims to improve administrative efficiency and "
    "support transparent grievance handling. Actual improvements "
    "will be evaluated through prototype testing."
)

story.append(PageBreak())


# PAGE 11 – IMPLEMENTATION AND TESTING

add_heading("10. Implementation and Testing Plan")

add_subheading("Development Phases")

add_table([
    ["Phase", "Activities"],
    ["Phase 1", "Requirement analysis and dataset preparation"],
    ["Phase 2", "Text preprocessing and model training"],
    ["Phase 3", "Website interface development"],
    ["Phase 4", "Database integration"],
    ["Phase 5", "AI module integration"],
    ["Phase 6", "Testing and improvements"],
], [100, 350])

add_subheading("Testing Strategy")

add_bullet("Test complaint submission functionality.")
add_bullet("Evaluate department classification accuracy.")
add_bullet("Test priority detection using sample complaints.")
add_bullet("Verify database storage and retrieval.")
add_bullet("Check duplicate detection results.")
add_bullet("Test dashboard filtering and status updates.")

add_subheading("Evaluation Metrics")

add_body(
    "Classification performance can be measured using accuracy, "
    "precision, recall and F1-score. Duplicate detection can be "
    "evaluated using manually verified sample pairs."
)

story.append(PageBreak())


# PAGE 12 – FUTURE SCOPE AND CONCLUSION

add_heading("11. Future Scope")

add_bullet("Multilingual complaint processing.")
add_bullet("Mobile application integration.")
add_bullet("SMS and email notifications.")
add_bullet("Advanced semantic search.")
add_bullet("Integration with government grievance portals.")
add_bullet("Analytics and department performance reports.")
add_bullet("Cloud-based deployment and scalable storage.")

add_heading("12. Conclusion")

add_body(
    "GrievanceAI proposes an AI-powered approach to simplify "
    "citizen grievance management. By combining Natural Language "
    "Processing, machine learning, complaint prioritization and "
    "centralized data management, the platform aims to support "
    "efficient complaint routing and monitoring."
)

add_body(
    "The proposed solution focuses on making grievance handling "
    "more organized, accessible and transparent while keeping "
    "human officers involved in important administrative decisions."
)

story.append(Spacer(1, 25))

add_body(
    "<b>GrievanceAI – Smarter Grievance Management Through AI</b>"
)

add_body(
    "Thank You"
)


# FINAL PDF GENERATION

def add_page_number(canvas, document):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(NAVY)
    canvas.drawString(45, 25, "GrievanceAI | Hackathon Proposal")
    canvas.drawRightString(
        A4[0] - 45, 25,
        f"Page {document.page}"
    )
    canvas.restoreState()


doc.build(
    story,
    onFirstPage=add_page_number,
    onLaterPages=add_page_number
)

print("PDF generation completed!")
print("Saved at:", os.path.abspath(OUTPUT_FILE))
