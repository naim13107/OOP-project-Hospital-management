"""
models/doctor.py
Doctor class — inherits from Person.
OOP Concepts: Inheritance, Method Overriding, Polymorphism, Encapsulation
"""

from models.person import Person
from database.db_config import DatabaseConnection


class Doctor(Person):
    """
    Represents a doctor in the hospital.
    OOP Concept: Inheritance from Person, Polymorphism via display_info / get_role
    """

    SPECIALIZATIONS = [
        "Cardiology", "Neurology", "Orthopedics", "Pediatrics",
        "Dermatology", "Oncology", "Psychiatry", "General Medicine",
        "Surgery", "Radiology", "Gynecology", "ENT", "Ophthalmology"
    ]

    def __init__(self, name, age, gender, phone="", email="", address="",
                 specialization="General Medicine", license_number="",
                 years_experience=0, consultation_fee=0.0, available_days=""):
        super().__init__(name, age, gender, phone, email, address)
        self.__specialization = specialization
        self.__license_number = license_number
        self.__years_experience = years_experience
        self.__consultation_fee = consultation_fee
        self.__available_days = available_days  # e.g. "Mon,Tue,Wed"

    # ── Properties ───────────────────────────────────────────────────────────

    @property
    def specialization(self):
        return self.__specialization

    @specialization.setter
    def specialization(self, value):
        self.__specialization = value

    @property
    def license_number(self):
        return self.__license_number

    @property
    def years_experience(self):
        return self.__years_experience

    @years_experience.setter
    def years_experience(self, value):
        if value < 0:
            raise ValueError("Experience cannot be negative.")
        self.__years_experience = value

    @property
    def consultation_fee(self):
        return self.__consultation_fee

    @consultation_fee.setter
    def consultation_fee(self, value):
        if value < 0:
            raise ValueError("Fee cannot be negative.")
        self.__consultation_fee = value

    @property
    def available_days(self):
        return self.__available_days

    # ── Abstract Method Implementations ──────────────────────────────────────

    def get_role(self) -> str:
        return "Doctor"

    def save(self) -> bool:
        db = DatabaseConnection()
        person_query = """
            INSERT INTO persons (name, age, gender, phone, email, address, person_type)
            VALUES (%s, %s, %s, %s, %s, %s, 'Doctor')
        """
        info = self.get_basic_info()
        person_id = db.execute_query(person_query, (
            info["Name"], info["Age"], info["Gender"],
            info["Phone"], info["Email"], info["Address"]
        ))

        if not person_id:
            return False

        self.id = person_id

        doctor_query = """
            INSERT INTO doctors (doctor_id, specialization, license_number,
                                 years_experience, consultation_fee, available_days)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        result = db.execute_query(doctor_query, (
            person_id, self.__specialization, self.__license_number,
            self.__years_experience, self.__consultation_fee, self.__available_days
        ))
        return result is not None

    def display_info(self) -> dict:
        info = self.get_basic_info()
        info.update({
            "Specialization": self.__specialization,
            "License No.": self.__license_number,
            "Experience (yrs)": self.__years_experience,
            "Consultation Fee": f"BDT {self.__consultation_fee:.2f}",
            "Available Days": self.__available_days,
        })
        return info

    # ── Business Logic Methods ────────────────────────────────────────────────

    def get_today_appointments(self) -> list:
        db = DatabaseConnection()
        return db.fetch_all(
            """SELECT a.*, p.name as patient_name, p.phone as patient_phone
               FROM appointments a
               JOIN persons p ON a.patient_id = p.id
               WHERE a.doctor_id = %s AND a.appointment_date = CURDATE()
               AND a.status = 'Scheduled'
               ORDER BY a.appointment_time""",
            (self._id,)
        )

    def get_schedule(self, from_date, to_date) -> list:
        db = DatabaseConnection()
        return db.fetch_all(
            """SELECT a.*, p.name as patient_name
               FROM appointments a
               JOIN persons p ON a.patient_id = p.id
               WHERE a.doctor_id = %s
               AND a.appointment_date BETWEEN %s AND %s
               ORDER BY a.appointment_date, a.appointment_time""",
            (self._id, from_date, to_date)
        )

    def is_available(self, date: str, time: str) -> bool:
        """Check if doctor has no conflicting appointment."""
        db = DatabaseConnection()
        result = db.fetch_one(
            """SELECT COUNT(*) as cnt FROM appointments
               WHERE doctor_id = %s AND appointment_date = %s
               AND appointment_time = %s AND status = 'Scheduled'""",
            (self._id, date, time)
        )
        return result["cnt"] == 0 if result else True

    def get_patient_count(self) -> int:
        db = DatabaseConnection()
        result = db.fetch_one(
            "SELECT COUNT(DISTINCT patient_id) as cnt FROM appointments WHERE doctor_id = %s",
            (self._id,)
        )
        return result["cnt"] if result else 0

    def get_total_revenue(self) -> float:
        db = DatabaseConnection()
        result = db.fetch_one(
            """SELECT SUM(b.amount) as total FROM billing b
               JOIN appointments a ON b.appointment_id = a.id
               WHERE a.doctor_id = %s AND b.payment_status = 'Paid'""",
            (self._id,)
        )
        return float(result["total"] or 0) if result else 0.0

    # ── Class / Static Methods ────────────────────────────────────────────────

    @classmethod
    def get_by_id(cls, doctor_id: int):
        db = DatabaseConnection()
        row = db.fetch_one(
            """SELECT p.*, d.specialization, d.license_number, d.years_experience,
                      d.consultation_fee, d.available_days
               FROM persons p JOIN doctors d ON p.id = d.doctor_id
               WHERE p.id = %s""",
            (doctor_id,)
        )
        if not row:
            return None
        doc = cls(
            name=row["name"], age=row["age"], gender=row["gender"],
            phone=row["phone"], email=row["email"], address=row["address"],
            specialization=row["specialization"],
            license_number=row["license_number"],
            years_experience=row["years_experience"],
            consultation_fee=float(row["consultation_fee"]),
            available_days=row["available_days"] or ""
        )
        doc.id = row["id"]
        return doc

    @classmethod
    def get_by_specialization(cls, specialization: str) -> list:
        db = DatabaseConnection()
        return db.fetch_all(
            """SELECT p.*, d.specialization, d.consultation_fee, d.years_experience
               FROM persons p JOIN doctors d ON p.id = d.doctor_id
               WHERE d.specialization = %s""",
            (specialization,)
        )

    @classmethod
    def get_all(cls) -> list:
        db = DatabaseConnection()
        return db.fetch_all(
            """SELECT p.*, d.specialization, d.consultation_fee, d.years_experience, d.license_number
               FROM persons p JOIN doctors d ON p.id = d.doctor_id
               ORDER BY p.name"""
        )

    @staticmethod
    def count_total() -> int:
        db = DatabaseConnection()
        result = db.fetch_one("SELECT COUNT(*) as cnt FROM doctors")
        return result["cnt"] if result else 0

    def __str__(self):
        return f"[Doctor] Dr. {self.name} | {self.__specialization} | Fee: BDT {self.__consultation_fee}"
