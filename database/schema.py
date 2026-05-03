"""
database/schema.py
Creates all MySQL tables required for the hospital system.
Run this once to initialize the database.
"""

import mysql.connector
from mysql.connector import Error

SCHEMA_SQL = """
CREATE DATABASE IF NOT EXISTS hospital_db;
USE hospital_db;

CREATE TABLE IF NOT EXISTS persons (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    age INT NOT NULL,
    gender ENUM('Male', 'Female', 'Other') NOT NULL,
    phone VARCHAR(15),
    email VARCHAR(100),
    address TEXT,
    person_type ENUM('Patient', 'Doctor', 'Nurse', 'Admin') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS patients (
    patient_id INT PRIMARY KEY,
    blood_group VARCHAR(5),
    medical_history TEXT,
    emergency_contact VARCHAR(15),
    FOREIGN KEY (patient_id) REFERENCES persons(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS doctors (
    doctor_id INT PRIMARY KEY,
    specialization VARCHAR(100) NOT NULL,
    license_number VARCHAR(50) UNIQUE NOT NULL,
    years_experience INT DEFAULT 0,
    consultation_fee DECIMAL(10, 2) DEFAULT 0.00,
    available_days VARCHAR(100),
    FOREIGN KEY (doctor_id) REFERENCES persons(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS nurses (
    nurse_id INT PRIMARY KEY,
    department VARCHAR(100),
    shift ENUM('Morning', 'Afternoon', 'Night') NOT NULL,
    assigned_ward VARCHAR(50),
    FOREIGN KEY (nurse_id) REFERENCES persons(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS admins (
    admin_id INT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    access_level ENUM('Super', 'Regular') DEFAULT 'Regular',
    FOREIGN KEY (admin_id) REFERENCES persons(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS appointments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,
    appointment_date DATE NOT NULL,
    appointment_time TIME NOT NULL,
    status ENUM('Scheduled', 'Completed', 'Cancelled', 'No-Show') DEFAULT 'Scheduled',
    reason TEXT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
    FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id)
);

CREATE TABLE IF NOT EXISTS medical_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,
    diagnosis TEXT NOT NULL,
    prescription TEXT,
    treatment_plan TEXT,
    visit_date DATE NOT NULL,
    follow_up_date DATE,
    record_type ENUM('OPD', 'IPD', 'Emergency') DEFAULT 'OPD',
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
    FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id)
);

CREATE TABLE IF NOT EXISTS billing (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    appointment_id INT,
    amount DECIMAL(10, 2) NOT NULL,
    description TEXT,
    payment_status ENUM('Pending', 'Paid', 'Partial', 'Waived') DEFAULT 'Pending',
    payment_method ENUM('Cash', 'Card', 'Insurance', 'Online') DEFAULT 'Cash',
    billing_date DATE NOT NULL,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
    FOREIGN KEY (appointment_id) REFERENCES appointments(id)
);

CREATE TABLE IF NOT EXISTS wards (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ward_name VARCHAR(50) NOT NULL,
    ward_type ENUM('General', 'ICU', 'Emergency', 'Pediatric', 'Maternity') NOT NULL,
    total_beds INT NOT NULL,
    occupied_beds INT DEFAULT 0,
    floor_number INT
);

CREATE TABLE IF NOT EXISTS admissions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    ward_id INT NOT NULL,
    admitting_doctor_id INT NOT NULL,
    admission_date DATE NOT NULL,
    discharge_date DATE,
    bed_number INT,
    status ENUM('Active', 'Discharged') DEFAULT 'Active',
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
    FOREIGN KEY (ward_id) REFERENCES wards(id),
    FOREIGN KEY (admitting_doctor_id) REFERENCES doctors(doctor_id)
);
"""


def setup_database(host="localhost", user="root", password="password"):
    """Run this function once to set up the full database schema."""
    try:
        conn = mysql.connector.connect(host=host, user=user, password=password)
        cursor = conn.cursor()
        for statement in SCHEMA_SQL.strip().split(";"):
            stmt = statement.strip()
            if stmt:
                cursor.execute(stmt)
        conn.commit()
        conn.close()
        print("[SCHEMA] Database and all tables created successfully!")
    except Error as e:
        print(f"[SCHEMA ERROR] {e}")


if __name__ == "__main__":
    setup_database()
