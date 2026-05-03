"""
utils/helpers.py
Utility functions and classes for the hospital system.
OOP Concepts: Static Methods, Class Methods, Utility Design Pattern
"""

import re
from datetime import date, datetime
from database.db_config import DatabaseConnection


class Validator:
    """
    Utility class with static validation methods.
    OOP Concept: Static Methods, utility class (no instance needed)
    """

    @staticmethod
    def is_valid_phone(phone: str) -> bool:
        pattern = r"^(\+880|880|0)?1[3-9]\d{8}$"
        return bool(re.match(pattern, phone.replace("-", "").replace(" ", "")))

    @staticmethod
    def is_valid_email(email: str) -> bool:
        pattern = r"^[\w\.-]+@[\w\.-]+\.\w{2,4}$"
        return bool(re.match(pattern, email))

    @staticmethod
    def is_valid_date(date_str: str) -> bool:
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    @staticmethod
    def is_future_date(date_str: str) -> bool:
        try:
            d = datetime.strptime(date_str, "%Y-%m-%d").date()
            return d >= date.today()
        except ValueError:
            return False

    @staticmethod
    def is_valid_time(time_str: str) -> bool:
        try:
            datetime.strptime(time_str, "%H:%M")
            return True
        except ValueError:
            return False

    @staticmethod
    def validate_age(age) -> int:
        age = int(age)
        if not (1 <= age <= 120):
            raise ValueError("Age must be between 1 and 120.")
        return age


class Formatter:
    """
    Utility class for consistent display formatting.
    OOP Concept: Static Methods
    """

    @staticmethod
    def print_header(title: str):
        width = 60
        print("\n" + "═" * width)
        print(f"  {title.upper()}")
        print("═" * width)

    @staticmethod
    def print_dict(data: dict):
        for key, value in data.items():
            print(f"  {key:<25}: {value}")

    @staticmethod
    def print_table(rows: list, columns: list):
        if not rows:
            print("  (No records found)")
            return
        col_widths = {col: max(len(col), max(len(str(row.get(col, ""))) for row in rows)) for col in columns}
        header = " | ".join(col.ljust(col_widths[col]) for col in columns)
        print("  " + header)
        print("  " + "-" * len(header))
        for row in rows:
            line = " | ".join(str(row.get(col, "")).ljust(col_widths[col]) for col in columns)
            print("  " + line)

    @staticmethod
    def currency(amount: float) -> str:
        return f"BDT {amount:,.2f}"

    @staticmethod
    def today() -> str:
        return date.today().strftime("%Y-%m-%d")


class ReportGenerator:
    """
    Generates summary reports by querying the database.
    OOP Concept: Composition (uses DatabaseConnection), Static/Class Methods
    """

    @staticmethod
    def daily_summary() -> dict:
        """Generate a summary of today's hospital activity."""
        db = DatabaseConnection()

        appointments_today = db.fetch_one(
            "SELECT COUNT(*) as cnt FROM appointments WHERE appointment_date = CURDATE()"
        )
        revenue_today = db.fetch_one(
            "SELECT SUM(amount) as total FROM billing WHERE billing_date = CURDATE() AND payment_status='Paid'"
        )
        new_patients = db.fetch_one(
            "SELECT COUNT(*) as cnt FROM persons WHERE DATE(created_at) = CURDATE() AND person_type = 'Patient'"
        )
        active_admissions = db.fetch_one(
            "SELECT COUNT(*) as cnt FROM admissions WHERE status = 'Active'"
        )

        return {
            "Date": Formatter.today(),
            "Appointments Today": appointments_today["cnt"] if appointments_today else 0,
            "Revenue Today": Formatter.currency(float(revenue_today["total"] or 0) if revenue_today else 0),
            "New Patients": new_patients["cnt"] if new_patients else 0,
            "Active Admissions": active_admissions["cnt"] if active_admissions else 0,
        }

    @staticmethod
    def doctor_performance() -> list:
        """Return list of doctors with their patient count and revenue."""
        db = DatabaseConnection()
        return db.fetch_all(
            """SELECT p.name, d.specialization,
                      COUNT(DISTINCT a.patient_id) as total_patients,
                      COUNT(a.id) as total_appointments,
                      COALESCE(SUM(CASE WHEN b.payment_status='Paid' THEN b.amount ELSE 0 END), 0) as revenue
               FROM doctors d
               JOIN persons p ON d.doctor_id = p.id
               LEFT JOIN appointments a ON d.doctor_id = a.doctor_id
               LEFT JOIN billing b ON a.id = b.appointment_id
               GROUP BY d.doctor_id, p.name, d.specialization
               ORDER BY revenue DESC"""
        )

    @staticmethod
    def ward_occupancy() -> list:
        """Return ward occupancy details."""
        db = DatabaseConnection()
        return db.fetch_all(
            """SELECT ward_name, ward_type, total_beds, occupied_beds,
                      (total_beds - occupied_beds) as available_beds,
                      ROUND((occupied_beds / total_beds) * 100, 1) as occupancy_rate
               FROM wards ORDER BY occupancy_rate DESC"""
        )

    @staticmethod
    def revenue_summary() -> dict:
        """Overall revenue breakdown."""
        db = DatabaseConnection()
        result = db.fetch_one(
            """SELECT 
                SUM(amount) as total_billed,
                SUM(CASE WHEN payment_status='Paid' THEN amount ELSE 0 END) as total_collected,
                SUM(CASE WHEN payment_status='Pending' THEN amount ELSE 0 END) as total_pending,
                COUNT(*) as total_bills
               FROM billing"""
        )
        if result:
            return {
                "Total Billed": Formatter.currency(float(result["total_billed"] or 0)),
                "Total Collected": Formatter.currency(float(result["total_collected"] or 0)),
                "Total Pending": Formatter.currency(float(result["total_pending"] or 0)),
                "Total Bills": result["total_bills"],
            }
        return {}
