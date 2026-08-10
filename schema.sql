CREATE DATABASE IF NOT EXISTS verbacure_db;
USE verbacure_db;

CREATE TABLE IF NOT EXISTS patients_reports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_name VARCHAR(100),
    patient_mobile VARCHAR(15) NOT NULL,
    patient_email VARCHAR(100),
    radiology_image_path VARCHAR(255),
    lab_report_path VARCHAR(255),
    diagnosis_summary TEXT,
    severity_flag VARCHAR(20) DEFAULT 'Normal',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
