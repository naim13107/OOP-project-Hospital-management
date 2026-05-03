"""
seed_data.py
Populates the database with sample data for testing.
Run AFTER setup_database() from schema.py.
"""

from database.db_config import DatabaseConnection
from database.schema import setup_database
from models.patient import Patient
from models.doctor import Doctor
from models.staff import Nurse, Admin
from models.appointment import Appointment, MedicalRecord
from models.billing import Bill, Ward


def seed():
    print("=" * 50)
    print("  SEEDING DATABASE WITH SAMPLE DATA")
    print("=" * 50)

    db = DatabaseConnection()
    db.connect(host="localhost", user="root", password="password", database="hospital_db")

    # ── Admin ────────────────────────────────────────────────────────────────
    print("\n[1] Creating Admin...")
    admin = Admin(
        name="Dr. Admin Khan", age=45, gender="Male",
        phone="01711111111", email="admin@hospital.com",
        address="Dhaka, Bangladesh",
        username="admin", password="admin123", access_level="Super"
    )
    admin.save()
    print(f"    Admin created → username: admin / password: admin123")

    # ── Wards ────────────────────────────────────────────────────────────────
    print("\n[2] Creating Wards...")
    wards_data = [
        ("General Ward A", "General", 30, 1),
        ("ICU Unit 1", "ICU", 10, 2),
        ("Emergency Bay", "Emergency", 15, 0),
        ("Pediatric Wing", "Pediatric", 20, 3),
        ("Maternity Suite", "Maternity", 12, 2),
    ]
    ward_ids = []
    for wn, wt, tb, fl in wards_data:
        w = Ward(ward_name=wn, ward_type=wt, total_beds=tb, floor_number=fl)
        w.save()
        ward_ids.append(w.id)
        print(f"    Ward: {wn} ({tb} beds)")

    # ── Doctors ──────────────────────────────────────────────────────────────
    print("\n[3] Creating Doctors...")
    doctors_data = [
        ("Dr. Arif Rahman", 52, "Male", "01811111111", "arif@hospital.com", "Gulshan, Dhaka",
         "Cardiology", "BMDC-1001", 25, 1500.00, "Sat,Sun,Mon,Tue,Wed"),
        ("Dr. Nadia Islam", 44, "Female", "01922222222", "nadia@hospital.com", "Dhanmondi, Dhaka",
         "Neurology", "BMDC-1002", 18, 1200.00, "Sat,Sun,Mon,Wed,Thu"),
        ("Dr. Kamal Hossain", 38, "Male", "01733333333", "kamal@hospital.com", "Mirpur, Dhaka",
         "Orthopedics", "BMDC-1003", 12, 1000.00, "Sun,Mon,Tue,Wed,Thu"),
        ("Dr. Farida Begum", 50, "Female", "01644444444", "farida@hospital.com", "Uttara, Dhaka",
         "Pediatrics", "BMDC-1004", 22, 800.00, "Sat,Sun,Tue,Wed,Thu"),
        ("Dr. Tariq Ahmed", 41, "Male", "01555555555", "tariq@hospital.com", "Banani, Dhaka",
         "General Medicine", "BMDC-1005", 15, 600.00, "Sat,Sun,Mon,Tue,Wed,Thu"),
    ]
    doctor_ids = []
    for d in doctors_data:
        doc = Doctor(
            name=d[0], age=d[1], gender=d[2], phone=d[3], email=d[4], address=d[5],
            specialization=d[6], license_number=d[7], years_experience=d[8],
            consultation_fee=d[9], available_days=d[10]
        )
        doc.save()
        doctor_ids.append(doc.id)
        print(f"    {d[0]} ({d[6]}) — ID: {doc.id}")

    # ── Patients ─────────────────────────────────────────────────────────────
    print("\n[4] Creating Patients...")
    patients_data = [
        ("Rahim Uddin", 45, "Male", "01701010101", "rahim@gmail.com", "Old Dhaka",
         "B+", "Hypertension, Diabetes Type 2", "01701010102"),
        ("Sultana Khatun", 32, "Female", "01802020202", "sultana@gmail.com", "Sylhet",
         "O+", "Asthma", "01802020203"),
        ("Jabir Ahmed", 67, "Male", "01903030303", "jabir@gmail.com", "Chittagong",
         "A-", "Heart disease, prior bypass surgery", "01903030304"),
        ("Reshma Akter", 28, "Female", "01604040404", "reshma@gmail.com", "Rajshahi",
         "AB+", "None", "01604040405"),
        ("Faruk Mia", 55, "Male", "01505050505", "faruk@gmail.com", "Khulna",
         "O-", "Diabetes, knee arthritis", "01505050506"),
    ]
    patient_ids = []
    for p in patients_data:
        pat = Patient(
            name=p[0], age=p[1], gender=p[2], phone=p[3], email=p[4], address=p[5],
            blood_group=p[6], medical_history=p[7], emergency_contact=p[8]
        )
        pat.save()
        patient_ids.append(pat.id)
        print(f"    {p[0]} (Blood: {p[6]}) — ID: {pat.id}")

    # ── Nurses ───────────────────────────────────────────────────────────────
    print("\n[5] Creating Nurses...")
    nurses_data = [
        ("Roksana Akter", 27, "Female", "01706060606", "Cardiology", "Morning", "General Ward A"),
        ("Monir Hossain", 31, "Male", "01807070707", "ICU", "Night", "ICU Unit 1"),
        ("Nasrin Sultana", 26, "Female", "01908080808", "Pediatrics", "Afternoon", "Pediatric Wing"),
    ]
    for n in nurses_data:
        nurse = Nurse(
            name=n[0], age=n[1], gender=n[2], phone=n[3],
            department=n[4], shift=n[5], assigned_ward=n[6]
        )
        nurse.save()
        print(f"    {n[0]} ({n[4]}, {n[5]}) — ID: {nurse.id}")

    # ── Appointments ─────────────────────────────────────────────────────────
    print("\n[6] Creating Appointments...")
    from datetime import date, timedelta
    today = date.today()

    appointments_data = [
        (patient_ids[0], doctor_ids[0], str(today), "09:00", "Chest pain and shortness of breath"),
        (patient_ids[1], doctor_ids[4], str(today), "10:30", "Fever and cough for 3 days"),
        (patient_ids[2], doctor_ids[0], str(today + timedelta(days=1)), "11:00", "Routine cardiac checkup"),
        (patient_ids[3], doctor_ids[2], str(today + timedelta(days=2)), "14:00", "Knee pain"),
        (patient_ids[4], doctor_ids[4], str(today - timedelta(days=3)), "09:30", "Blood sugar monitoring"),
    ]
    appt_ids = []
    for a in appointments_data:
        appt = Appointment(
            patient_id=a[0], doctor_id=a[1],
            appointment_date=a[2], appointment_time=a[3], reason=a[4]
        )
        appt.save()
        appt_ids.append(appt.id)

        # Create billing for each
        doc = Doctor.get_by_id(a[1])
        if doc:
            bill = Bill(
                patient_id=a[0], amount=doc.consultation_fee,
                description=f"Consultation — {doc.name}",
                billing_date=a[2], appointment_id=appt.id
            )
            bill.save()

    print(f"    {len(appt_ids)} appointments + bills created.")

    # ── Medical Records ───────────────────────────────────────────────────────
    print("\n[7] Creating Medical Records...")
    from datetime import date
    record = MedicalRecord(
        patient_id=patient_ids[0], doctor_id=doctor_ids[0],
        diagnosis="Hypertensive Heart Disease",
        prescription="Amlodipine 5mg OD, Losartan 50mg OD",
        treatment_plan="Low sodium diet, daily 30 min walk, recheck in 1 month",
        visit_date=str(date.today()),
        follow_up_date=str(date.today() + timedelta(days=30)),
        record_type="OPD"
    )
    record.save()

    record2 = MedicalRecord(
        patient_id=patient_ids[4], doctor_id=doctor_ids[4],
        diagnosis="Type 2 Diabetes Mellitus",
        prescription="Metformin 500mg BD, Glimepiride 1mg OD",
        treatment_plan="Diabetic diet, HbA1c in 3 months",
        visit_date=str(date.today() - timedelta(days=3)),
        record_type="OPD"
    )
    record2.save()
    print("    2 medical records created.")

    print("\n" + "=" * 50)
    print("  ✓ Database seeded successfully!")
    print("  → Login with: admin / admin123")
    print("=" * 50)
    db.close()


if __name__ == "__main__":
    setup_database(password="your_password")
    seed()
