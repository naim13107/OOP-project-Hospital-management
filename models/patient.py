"""
models/patient.py
Patient class — inherits from Person.
OOP Concepts: Inheritance, Method Overriding, Encapsulation, Polymorphism
"""

from models.person import Person
from database.db_config import DatabaseConnection


class Patient(Person):
    """
    Represents a patient in the hospital.
    OOP Concept: Inheritance from Person, Encapsulation
    """

    VALID_BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]

    def __init__(self, name, age, gender, phone="", email="", address="",
                 blood_group="", medical_history="", emergency_contact=""):
        super().__init__(name, age, gender, phone, email, address)
        self.__blood_group = self._validate_blood_group(blood_group)
        self.__medical_history = medical_history
        self.__emergency_contact = emergency_contact

    # ── Properties ───────────────────────────────────────────────────────────

    @property
    def blood_group(self):
        return self.__blood_group

    @blood_group.setter
    def blood_group(self, value):
        self.__blood_group = self._validate_blood_group(value)

    @property
    def medical_history(self):
        return self.__medical_history

    @medical_history.setter
    def medical_history(self, value):
        self.__medical_history = value

    @property
    def emergency_contact(self):
        return self.__emergency_contact

    # ── Private Helpers ───────────────────────────────────────────────────────

    def _validate_blood_group(self, bg):
        if bg and bg.upper() not in self.VALID_BLOOD_GROUPS:
            raise ValueError(f"Invalid blood group. Must be one of {self.VALID_BLOOD_GROUPS}")
        return bg.upper() if bg else ""

    # ── Abstract Method Implementations ──────────────────────────────────────

    def get_role(self) -> str:
        return "Patient"

    def save(self) -> bool:
        """Insert patient into DB. Returns True on success."""
        db = DatabaseConnection()
        basic = self.get_basic_info()

        # Insert into persons table
        person_query = """
            INSERT INTO persons (name, age, gender, phone, email, address, person_type)
            VALUES (%s, %s, %s, %s, %s, %s, 'Patient')
        """
        person_id = db.execute_query(person_query, (
            basic["Name"], basic["Age"], basic["Gender"],
            basic["Phone"], basic["Email"], basic["Address"]
        ))

        if not person_id:
            return False

        self.id = person_id

        # Insert into patients table
        patient_query = """
            INSERT INTO patients (patient_id, blood_group, medical_history, emergency_contact)
            VALUES (%s, %s, %s, %s)
        """
        result = db.execute_query(patient_query, (
            person_id, self.__blood_group, self.__medical_history, self.__emergency_contact
        ))
        return result is not None

    def display_info(self) -> dict:
        """Override: Returns complete patient info dict."""
        info = self.get_basic_info()
        info.update({
            "Blood Group": self.__blood_group,
            "Medical History": self.__medical_history,
            "Emergency Contact": self.__emergency_contact,
        })
        return info

    def update_medical_history(self, new_entry: str):
        """Append to medical history and update DB."""
        self.__medical_history = (self.__medical_history or "") + f"\n[{self._created_at.date()}] {new_entry}"
        db = DatabaseConnection()
        db.execute_query(
            "UPDATE patients SET medical_history = %s WHERE patient_id = %s",
            (self.__medical_history, self._id)
        )

    def get_appointments(self) -> list:
        """Fetch all appointments for this patient from DB."""
        db = DatabaseConnection()
        return db.fetch_all(
            """SELECT a.*, p.name as doctor_name 
               FROM appointments a
               JOIN persons p ON a.doctor_id = p.id
               WHERE a.patient_id = %s ORDER BY a.appointment_date DESC""",
            (self._id,)
        )

    def get_medical_records(self) -> list:
        """Fetch all medical records for this patient."""
        db = DatabaseConnection()
        return db.fetch_all(
            """SELECT mr.*, p.name as doctor_name
               FROM medical_records mr
               JOIN persons p ON mr.doctor_id = p.id
               WHERE mr.patient_id = %s ORDER BY mr.visit_date DESC""",
            (self._id,)
        )

    def get_billing_summary(self) -> dict:
        """Get total billing info for this patient."""
        db = DatabaseConnection()
        result = db.fetch_one(
            """SELECT 
                SUM(amount) as total_billed,
                SUM(CASE WHEN payment_status='Paid' THEN amount ELSE 0 END) as total_paid,
                SUM(CASE WHEN payment_status='Pending' THEN amount ELSE 0 END) as total_pending
               FROM billing WHERE patient_id = %s""",
            (self._id,)
        )
        return result or {}

    # ── Class Methods ─────────────────────────────────────────────────────────

    @classmethod
    def get_by_id(cls, patient_id: int):
        """Factory method: Load a Patient from the database by ID."""
        db = DatabaseConnection()
        row = db.fetch_one(
            """SELECT p.*, pt.blood_group, pt.medical_history, pt.emergency_contact
               FROM persons p JOIN patients pt ON p.id = pt.patient_id
               WHERE p.id = %s""",
            (patient_id,)
        )
        if not row:
            return None

        patient = cls(
            name=row["name"], age=row["age"], gender=row["gender"],
            phone=row["phone"], email=row["email"], address=row["address"],
            blood_group=row["blood_group"] or "",
            medical_history=row["medical_history"] or "",
            emergency_contact=row["emergency_contact"] or ""
        )
        patient.id = row["id"]
        return patient

    @classmethod
    def search(cls, keyword: str) -> list:
        """Search patients by name or phone."""
        db = DatabaseConnection()
        return db.fetch_all(
            """SELECT p.*, pt.blood_group, pt.emergency_contact
               FROM persons p JOIN patients pt ON p.id = pt.patient_id
               WHERE p.name LIKE %s OR p.phone LIKE %s""",
            (f"%{keyword}%", f"%{keyword}%")
        )

    @classmethod
    def get_all(cls) -> list:
        """Retrieve all patients."""
        db = DatabaseConnection()
        return db.fetch_all(
            """SELECT p.*, pt.blood_group, pt.emergency_contact
               FROM persons p JOIN patients pt ON p.id = pt.patient_id
               ORDER BY p.created_at DESC"""
        )

    # ── Static Methods ────────────────────────────────────────────────────────

    @staticmethod
    def count_total() -> int:
        """Return total number of patients."""
        db = DatabaseConnection()
        result = db.fetch_one("SELECT COUNT(*) as cnt FROM patients")
        return result["cnt"] if result else 0

    def __str__(self):
        return f"[Patient] {self.name} | Blood: {self.__blood_group} | ID: {self._id}"
