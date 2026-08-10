import streamlit as st
import mysql.connector
import os
from PIL import Image
from twilio.rest import Client
import smtplib
from email.message import EmailMessage

# ---------------------------------------------------------
# 1. DATABASE CONNECTION
# ---------------------------------------------------------
def get_db_connection():
    return mysql.connector.connect(
        host=st.secrets["mysql"]["host"],
        user=st.secrets["mysql"]["user"],
        password=st.secrets["mysql"]["password"],
        database=st.secrets["mysql"]["database"],
        port=int(st.secrets["mysql"].get("port", 3306))
    )

def save_to_db(name, mobile, email, diag_text, severity):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = """
        INSERT INTO patients_reports 
        (patient_name, patient_mobile, patient_email, diagnosis_summary, severity_flag) 
        VALUES (%s, %s, %s, %s, %s)
    """
    cursor.execute(query, (name, mobile, email, diag_text, severity))
    conn.commit()
    cursor.close()
    conn.close()

# ---------------------------------------------------------
# 2. MOCK AI DEEP LEARNING ANALYSIS ENGINE
# ---------------------------------------------------------
def run_verba_cure_ai(radiology_img, lab_report_file):
    """
    Integrate your PyTorch / TensorFlow / MONAI models here.
    - Computer Vision Model (e.g., ResNet/EfficientNet/DenseNet) for Radiology.
    - OCR (Tesseract / EasyOCR) + LLM for Lab Report text extraction.
    """
    # Placeholder analysis logic
    findings = [
        "Radiology Image Analysis: Clear lungs, no active infiltrates detected.",
        "Lab Report Analysis: Hemoglobin levels within normal limits (14.2 g/dL).",
        "AI Diagnostic Impression: Overall low risk."
    ]
    summary = "\n".join(findings)
    severity = "Normal"
    return summary, severity

# ---------------------------------------------------------
# 3. DISPATCH ENGINES (WHATSAPP & EMAIL)
# ---------------------------------------------------------
def send_whatsapp(mobile_number, text_message):
    account_sid = st.secrets["twilio"]["account_sid"]
    auth_token = st.secrets["twilio"]["auth_token"]
    from_whatsapp = st.secrets["twilio"]["from_number"] # e.g. 'whatsapp:+14155238886'
    
    client = Client(account_sid, auth_token)
    message = client.messages.create(
        body=text_message,
        from_=from_whatsapp,
        to=f"whatsapp:{mobile_number}"
    )
    return message.sid

def send_email(recipient_email, subject, body):
    sender_email = st.secrets["smtp"]["email"]
    sender_password = st.secrets["smtp"]["password"]

    msg = EmailMessage()
    msg.set_content(body)
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = recipient_email

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender_email, sender_password)
        server.send_message(msg)

# ---------------------------------------------------------
# 4. STREAMLIT UI
# ---------------------------------------------------------
st.set_page_config(page_title="VerbaCureAI - Diagnostic Portal", layout="wide")
st.title("🏥 VerbaCureAI Lab Diagnostic Workbench")

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("1. Patient Information")
    p_name = st.text_input("Patient Name")
    p_mobile = st.text_input("Patient Mobile (+CountryCode)", "+91")
    p_email = st.text_input("Patient Email")

    st.subheader("2. Medical Inputs")
    rad_file = st.file_uploader("Upload Radiology Scan (X-Ray/CT/DICOM)", type=["png", "jpg", "jpeg", "dcm"])
    lab_file = st.file_uploader("Upload Lab Report PDF/Image", type=["png", "jpg", "pdf"])

    submit = st.button("Run AI Diagnosis & Dispatch", type="primary")

with col2:
    st.subheader("3. AI Diagnostic Analysis")
    if submit:
        if not p_mobile or not (rad_file or lab_file):
            st.error("Please provide patient mobile number and at least one medical input.")
        else:
            with st.spinner("Analyzing scans & processing report..."):
                summary, severity = run_verba_cure_ai(rad_file, lab_file)
                
                # Save to MySQL
                save_to_db(p_name, p_mobile, p_email, summary, severity)
                st.success("Analysis complete and recorded in MySQL database!")

                # Display Results
                st.text_area("AI Diagnostic Summary", summary, height=180)

                # Dispatch WhatsApp
                wa_msg = f"Hello {p_name},\nYour VerbaCureAI Diagnostic Report is ready:\n\n{summary}"
                try:
                    send_whatsapp(p_mobile, wa_msg)
                    st.info(f"WhatsApp report dispatched to {p_mobile}")
                except Exception as e:
                    st.error(f"WhatsApp delivery failed: {e}")

                # Dispatch Email
                if p_email:
                    try:
                        send_email(p_email, "VerbaCureAI Diagnostic Report", wa_msg)
                        st.info(f"Email report sent to {p_email}")
                    except Exception as e:
                        st.error(f"Email delivery failed: {e}")
