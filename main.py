"""
main.py
Main entry point — Terminal-based interactive CLI menu for the hospital system.
OOP Concepts: Uses all classes. Demonstrates Polymorphism, Inheritance, etc.
"""

import sys
from database.db_config import DatabaseConnection
from models.patient import Patient
from models.doctor import Doctor
from models.staff import Nurse, Admin
from models.appointment import Appointment, MedicalRecord
from models.billing import Bill, Ward
from utils.helpers import Formatter, Validator, ReportGenerator


# ─── Global DB Instance (Singleton) ──────────────────────────────────────────
db = DatabaseConnection()
current_user = None  # Logged in Admin object


# ─── Authentication ───────────────────────────────────────────────────────────

def login():
    global current_user
    Formatter.print_header("Hospital Management System — Login")
    username = input("  Username: ").strip()
    password = input("  Password: ").strip()
    user = Admin.login(username, password)
    if user:
        current_user = user
        print(f"\n  Welcome, {user.name}! [{user.access_level} Access]\n")
        return True
    print("\n  ✗ Invalid credentials. Try again.\n")
    return False


# ─── Patient Management ───────────────────────────────────────────────────────

def patient_menu():
    while True:
        Formatter.print_header("Patient Management")
        print("  1. Add New Patient")
        print("  2. View All Patients")
        print("  3. Search Patient")
        print("  4. View Patient Profile")
        print("  5. Back to Main Menu")
        choice = input("\n  Choose: ").strip()

        if choice == "1":
            add_patient()
        elif choice == "2":
            view_all_patients()
        elif choice == "3":
            search_patient()
        elif choice == "4":
            view_patient_profile()
        elif choice == "5":
            break


def add_patient():
    Formatter.print_header("Add New Patient")
    try:
        name = input("  Full Name: ").strip()
        age = Validator.validate_age(input("  Age: ").strip())
        gender = input("  Gender (Male/Female/Other): ").strip().title()
        phone = input("  Phone: ").strip()
        email = input("  Email: ").strip()
        address = input("  Address: ").strip()
        blood_group = input("  Blood Group (e.g., A+): ").strip()
        emergency = input("  Emergency Contact: ").strip()
        history = input("  Known Medical History: ").strip()

        patient = Patient(
            name=name, age=age, gender=gender,
            phone=phone, email=email, address=address,
            blood_group=blood_group, medical_history=history,
            emergency_contact=emergency
        )
        if patient.save():
            print(f"\n  ✓ Patient '{name}' registered! ID: {patient.id}")
        else:
            print("\n  ✗ Failed to save patient.")
    except Exception as e:
        print(f"\n  ✗ Error: {e}")


def view_all_patients():
    Formatter.print_header("All Patients")
    patients = Patient.get_all()
    cols = ["id", "name", "age", "gender", "blood_group", "phone", "emergency_contact"]
    Formatter.print_table(patients, cols)
    print(f"\n  Total: {Patient.count_total()} patients")


def search_patient():
    keyword = input("\n  Enter name or phone: ").strip()
    results = Patient.search(keyword)
    if results:
        Formatter.print_table(results, ["id", "name", "age", "blood_group", "phone"])
    else:
        print("  No patients found.")


def view_patient_profile():
    pid = input("\n  Enter Patient ID: ").strip()
    patient = Patient.get_by_id(int(pid))
    if not patient:
        print("  Patient not found.")
        return
    Formatter.print_header(f"Patient Profile — {patient.name}")
    Formatter.print_dict(patient.display_info())

    print("\n  --- Medical Records ---")
    records = patient.get_medical_records()
    if records:
        Formatter.print_table(records, ["id", "record_type", "diagnosis", "visit_date", "doctor_name"])
    else:
        print("  No records yet.")

    print("\n  --- Appointments ---")
    appts = patient.get_appointments()
    if appts:
        Formatter.print_table(appts, ["id", "appointment_date", "appointment_time", "status", "doctor_name"])
    else:
        print("  No appointments yet.")

    print("\n  --- Billing Summary ---")
    billing = patient.get_billing_summary()
    if billing:
        Formatter.print_dict({
            "Total Billed": Formatter.currency(float(billing.get("total_billed") or 0)),
            "Total Paid": Formatter.currency(float(billing.get("total_paid") or 0)),
            "Total Pending": Formatter.currency(float(billing.get("total_pending") or 0)),
        })


# ─── Doctor Management ────────────────────────────────────────────────────────

def doctor_menu():
    while True:
        Formatter.print_header("Doctor Management")
        print("  1. Add New Doctor")
        print("  2. View All Doctors")
        print("  3. View Doctor Schedule")
        print("  4. Back to Main Menu")
        choice = input("\n  Choose: ").strip()

        if choice == "1":
            add_doctor()
        elif choice == "2":
            view_all_doctors()
        elif choice == "3":
            view_doctor_schedule()
        elif choice == "4":
            break


def add_doctor():
    Formatter.print_header("Add New Doctor")
    try:
        name = input("  Full Name: ").strip()
        age = Validator.validate_age(input("  Age: ").strip())
        gender = input("  Gender (Male/Female/Other): ").strip().title()
        phone = input("  Phone: ").strip()
        email = input("  Email: ").strip()
        address = input("  Address: ").strip()
        print(f"\n  Specializations: {', '.join(Doctor.SPECIALIZATIONS)}")
        spec = input("  Specialization: ").strip()
        license_no = input("  License Number: ").strip()
        exp = int(input("  Years of Experience: ").strip())
        fee = float(input("  Consultation Fee (BDT): ").strip())
        days = input("  Available Days (e.g., Mon,Tue,Wed): ").strip()

        doctor = Doctor(
            name=name, age=age, gender=gender,
            phone=phone, email=email, address=address,
            specialization=spec, license_number=license_no,
            years_experience=exp, consultation_fee=fee,
            available_days=days
        )
        if doctor.save():
            print(f"\n  ✓ Dr. {name} registered! ID: {doctor.id}")
        else:
            print("\n  ✗ Failed to save doctor.")
    except Exception as e:
        print(f"\n  ✗ Error: {e}")


def view_all_doctors():
    Formatter.print_header("All Doctors")
    docs = Doctor.get_all()
    Formatter.print_table(docs, ["id", "name", "specialization", "years_experience", "consultation_fee"])
    print(f"\n  Total: {Doctor.count_total()} doctors")


def view_doctor_schedule():
    did = input("\n  Enter Doctor ID: ").strip()
    from_d = input("  From Date (YYYY-MM-DD): ").strip()
    to_d = input("  To Date (YYYY-MM-DD): ").strip()
    doctor = Doctor.get_by_id(int(did))
    if not doctor:
        print("  Doctor not found.")
        return
    schedule = doctor.get_schedule(from_d, to_d)
    Formatter.print_header(f"Schedule — Dr. {doctor.name}")
    Formatter.print_table(schedule, ["id", "appointment_date", "appointment_time", "patient_name", "status"])


# ─── Appointments ─────────────────────────────────────────────────────────────

def appointment_menu():
    while True:
        Formatter.print_header("Appointment Management")
        print("  1. Book Appointment")
        print("  2. Today's Appointments")
        print("  3. All Appointments")
        print("  4. Update Appointment Status")
        print("  5. Back to Main Menu")
        choice = input("\n  Choose: ").strip()

        if choice == "1":
            book_appointment()
        elif choice == "2":
            today_appointments()
        elif choice == "3":
            all_appointments()
        elif choice == "4":
            update_appointment_status()
        elif choice == "5":
            break


def book_appointment():
    Formatter.print_header("Book Appointment")
    try:
        pid = int(input("  Patient ID: ").strip())
        did = int(input("  Doctor ID: ").strip())
        appt_date = input("  Date (YYYY-MM-DD): ").strip()
        appt_time = input("  Time (HH:MM): ").strip()

        if not Validator.is_valid_date(appt_date):
            print("  Invalid date format.")
            return
        if not Validator.is_future_date(appt_date):
            print("  Date must be today or in the future.")
            return

        doctor = Doctor.get_by_id(did)
        if doctor and not doctor.is_available(appt_date, appt_time):
            print(f"  ✗ Dr. {doctor.name} is not available at that time.")
            return

        reason = input("  Reason for Visit: ").strip()
        appt = Appointment(
            patient_id=pid, doctor_id=did,
            appointment_date=appt_date, appointment_time=appt_time,
            reason=reason
        )
        if appt.save():
            print(f"\n  ✓ Appointment booked! ID: {appt.id}")
            # Auto-create bill for consultation fee
            if doctor:
                bill = Bill(
                    patient_id=pid, amount=doctor.consultation_fee,
                    description=f"Consultation fee — Dr. {doctor.name}",
                    billing_date=appt_date, appointment_id=appt.id
                )
                bill.save()
                print(f"  ✓ Bill created: {Formatter.currency(doctor.consultation_fee)}")
        else:
            print("  ✗ Failed to book appointment.")
    except Exception as e:
        print(f"\n  ✗ Error: {e}")


def today_appointments():
    Formatter.print_header("Today's Appointments")
    appts = Appointment.get_today()
    Formatter.print_table(appts, ["id", "appointment_time", "patient_name", "doctor_name", "status", "reason"])
    print(f"\n  Total today: {Appointment.count_today()}")


def all_appointments():
    Formatter.print_header("All Appointments")
    appts = Appointment.get_all()
    Formatter.print_table(appts, ["id", "appointment_date", "appointment_time", "patient_name", "doctor_name", "status"])


def update_appointment_status():
    aid = input("\n  Appointment ID: ").strip()
    print(f"  Statuses: {', '.join(Appointment.VALID_STATUSES)}")
    new_status = input("  New Status: ").strip()
    db = DatabaseConnection()
    db.execute_query(
        "UPDATE appointments SET status = %s WHERE id = %s", (new_status, int(aid))
    )
    print("  ✓ Status updated.")


# ─── Medical Records ──────────────────────────────────────────────────────────

def medical_record_menu():
    while True:
        Formatter.print_header("Medical Records")
        print("  1. Add Medical Record")
        print("  2. View Records for Patient")
        print("  3. Back to Main Menu")
        choice = input("\n  Choose: ").strip()
        if choice == "1":
            add_medical_record()
        elif choice == "2":
            pid = int(input("  Patient ID: ").strip())
            records = MedicalRecord.get_for_patient(pid)
            Formatter.print_table(records, ["id", "record_type", "diagnosis", "visit_date", "doctor_name", "follow_up_date"])
        elif choice == "3":
            break


def add_medical_record():
    Formatter.print_header("Add Medical Record")
    try:
        pid = int(input("  Patient ID: ").strip())
        did = int(input("  Doctor ID: ").strip())
        diagnosis = input("  Diagnosis: ").strip()
        prescription = input("  Prescription: ").strip()
        treatment = input("  Treatment Plan: ").strip()
        visit_date = input("  Visit Date (YYYY-MM-DD): ").strip()
        follow_up = input("  Follow-up Date (leave blank if none): ").strip() or None
        print(f"  Types: {', '.join(MedicalRecord.RECORD_TYPES)}")
        rec_type = input("  Record Type: ").strip()

        record = MedicalRecord(
            patient_id=pid, doctor_id=did, diagnosis=diagnosis,
            prescription=prescription, treatment_plan=treatment,
            visit_date=visit_date, follow_up_date=follow_up, record_type=rec_type
        )
        if record.save():
            print(f"\n  ✓ Medical record saved! ID: {record.id}")
        else:
            print("  ✗ Failed to save record.")
    except Exception as e:
        print(f"\n  ✗ Error: {e}")


# ─── Billing ─────────────────────────────────────────────────────────────────

def billing_menu():
    while True:
        Formatter.print_header("Billing Management")
        print("  1. View Patient Bills")
        print("  2. Mark Bill as Paid")
        print("  3. Add Manual Bill")
        print("  4. Revenue Summary")
        print("  5. Back to Main Menu")
        choice = input("\n  Choose: ").strip()

        if choice == "1":
            pid = int(input("  Patient ID: ").strip())
            bills = Bill.get_for_patient(pid)
            Formatter.print_table(bills, ["id", "amount", "description", "payment_status", "billing_date"])
        elif choice == "2":
            bid = int(input("  Bill ID: ").strip())
            print(f"  Methods: {', '.join(Bill.PAYMENT_METHODS)}")
            method = input("  Payment Method: ").strip()
            db_conn = DatabaseConnection()
            db_conn.execute_query(
                "UPDATE billing SET payment_status='Paid', payment_method=%s WHERE id=%s",
                (method, bid)
            )
            print("  ✓ Bill marked as paid.")
        elif choice == "3":
            add_manual_bill()
        elif choice == "4":
            Formatter.print_header("Revenue Summary")
            Formatter.print_dict(ReportGenerator.revenue_summary())
        elif choice == "5":
            break


def add_manual_bill():
    Formatter.print_header("Add Manual Bill")
    try:
        pid = int(input("  Patient ID: ").strip())
        amount = float(input("  Amount (BDT): ").strip())
        desc = input("  Description: ").strip()
        bill = Bill(
            patient_id=pid, amount=amount,
            description=desc, billing_date=Formatter.today()
        )
        if bill.save():
            print(f"\n  ✓ Bill created! ID: {bill.id}")
    except Exception as e:
        print(f"\n  ✗ Error: {e}")


# ─── Reports ──────────────────────────────────────────────────────────────────

def reports_menu():
    while True:
        Formatter.print_header("Reports & Analytics")
        print("  1. Daily Summary")
        print("  2. Doctor Performance")
        print("  3. Ward Occupancy")
        print("  4. Revenue Summary")
        print("  5. Back to Main Menu")
        choice = input("\n  Choose: ").strip()

        if choice == "1":
            Formatter.print_header("Daily Summary")
            Formatter.print_dict(ReportGenerator.daily_summary())
        elif choice == "2":
            Formatter.print_header("Doctor Performance")
            perf = ReportGenerator.doctor_performance()
            Formatter.print_table(perf, ["name", "specialization", "total_patients", "total_appointments", "revenue"])
        elif choice == "3":
            Formatter.print_header("Ward Occupancy")
            wards = ReportGenerator.ward_occupancy()
            Formatter.print_table(wards, ["ward_name", "ward_type", "total_beds", "occupied_beds", "available_beds", "occupancy_rate"])
        elif choice == "4":
            Formatter.print_header("Revenue Summary")
            Formatter.print_dict(ReportGenerator.revenue_summary())
        elif choice == "5":
            break


# ─── Ward Management ──────────────────────────────────────────────────────────

def ward_menu():
    while True:
        Formatter.print_header("Ward Management")
        print("  1. View All Wards")
        print("  2. Add New Ward")
        print("  3. Back to Main Menu")
        choice = input("\n  Choose: ").strip()

        if choice == "1":
            wards = Ward.get_all()
            Formatter.print_table(wards, ["id", "ward_name", "ward_type", "total_beds", "occupied_beds", "floor_number"])
        elif choice == "2":
            name = input("  Ward Name: ").strip()
            print(f"  Types: {', '.join(Ward.WARD_TYPES)}")
            wtype = input("  Ward Type: ").strip()
            beds = int(input("  Total Beds: ").strip())
            floor = int(input("  Floor Number: ").strip())
            ward = Ward(ward_name=name, ward_type=wtype, total_beds=beds, floor_number=floor)
            if ward.save():
                print(f"  ✓ Ward added! ID: {ward.id}")
        elif choice == "3":
            break


# ─── Staff Management ─────────────────────────────────────────────────────────

def staff_menu():
    while True:
        Formatter.print_header("Staff Management")
        print("  1. Add Nurse")
        print("  2. View All Nurses")
        print("  3. Back to Main Menu")
        choice = input("\n  Choose: ").strip()
        if choice == "1":
            try:
                name = input("  Name: ").strip()
                age = Validator.validate_age(input("  Age: ").strip())
                gender = input("  Gender: ").strip().title()
                phone = input("  Phone: ").strip()
                dept = input("  Department: ").strip()
                shift = input("  Shift (Morning/Afternoon/Night): ").strip().title()
                ward = input("  Assigned Ward: ").strip()
                nurse = Nurse(name=name, age=age, gender=gender, phone=phone,
                              department=dept, shift=shift, assigned_ward=ward)
                if nurse.save():
                    print(f"  ✓ Nurse added! ID: {nurse.id}")
            except Exception as e:
                print(f"  ✗ Error: {e}")
        elif choice == "2":
            nurses = Nurse.get_all()
            Formatter.print_table(nurses, ["id", "name", "department", "shift", "assigned_ward"])
        elif choice == "3":
            break


# ─── Main Menu ────────────────────────────────────────────────────────────────

def main_menu():
    while True:
        Formatter.print_header(f"Main Menu — Logged in as: {current_user.name}")
        print("  1. Patient Management")
        print("  2. Doctor Management")
        print("  3. Appointments")
        print("  4. Medical Records")
        print("  5. Billing")
        print("  6. Wards")
        print("  7. Staff (Nurses)")
        print("  8. Reports & Analytics")
        print("  9. Logout")
        print("  0. Exit")

        choice = input("\n  Choose: ").strip()
        menu_map = {
            "1": patient_menu,
            "2": doctor_menu,
            "3": appointment_menu,
            "4": medical_record_menu,
            "5": billing_menu,
            "6": ward_menu,
            "7": staff_menu,
            "8": reports_menu,
        }
        if choice in menu_map:
            menu_map[choice]()
        elif choice == "9":
            print("\n  Logged out successfully.")
            return False
        elif choice == "0":
            print("\n  Goodbye!\n")
            sys.exit(0)


# ─── Entry Point ──────────────────────────────────────────────────────────────

def main():
    print("\n" + "█" * 60)
    print("  SMART HOSPITAL MANAGEMENT SYSTEM")
    print("  Powered by Python OOP + MySQL")
    print("█" * 60)

    # Connect to DB
    db.connect(
        host="localhost",
        user="root",
        password="password", 
        database="hospital_db"
    )

    # Login loop
    while True:
        logged_in = login()
        if logged_in:
            stay = True
            while stay:
                stay = main_menu()

    db.close()


if __name__ == "__main__":
    main()
