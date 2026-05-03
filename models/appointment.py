"""
models/appointment.py
Appointment and MedicalRecord classes.
OOP Concepts: Encapsulation, Inheritance, Composition, Static/Class Methods
"""

from datetime import date, datetime
from database.db_config import DatabaseConnection


class Appointment:
    """
    Represents a scheduled appointment between a patient and doctor.
    OOP Concept: Encapsulation, Composition (uses Patient and Doctor by ID)
    """

    VALID_STATUSES = ["Scheduled", "Completed", "Cancelled", "No-Show"]

    def __init__(self, patient_id: int, doctor_id: int,
                 appointment_date: str, appointment_time: str,
                 reason: str = "", notes: str = "", status: str = "Scheduled"):
        self.__patient_id = patient_id
        self.__doctor_id = doctor_id
        self.__appointment_date = appointment_date
        self.__appointment_time = appointment_time
        self.__reason = reason
        self.__notes = notes
        self.__status = status
        self._id = None

    # ── Properties ───────────────────────────────────────────────────────────

    @property
    def id(self):
        return self._id

    @property
    def patient_id(self):
        return self.__patient_id

    @property
    def doctor_id(self):
        return self.__doctor_id

    @property
    def appointment_date(self):
        return self.__appointment_date

    @property
    def appointment_time(self):
        return self.__appointment_time

    @property
    def status(self):
        return self.__status

    @status.setter
    def status(self, value):
        if value not in self.VALID_STATUSES:
            raise ValueError(f"Status must be one of {self.VALID_STATUSES}")
        self.__status = value
        if self._id:
            db = DatabaseConnection()
            db.execute_query(
                "UPDATE appointments SET status = %s WHERE id = %s",
                (value, self._id)
            )

    @property
    def reason(self):
        return self.__reason

    @property
    def notes(self):
        return self.__notes

    @notes.setter
    def notes(self, value):
        self.__notes = value
        if self._id:
            db = DatabaseConnection()
            db.execute_query(
                "UPDATE appointments SET notes = %s WHERE id = %s",
                (value, self._id)
            )

    # ── Core Methods ──────────────────────────────────────────────────────────

    def save(self) -> bool:
        db = DatabaseConnection()
        appt_id = db.execute_query(
            """INSERT INTO appointments (patient_id, doctor_id, appointment_date,
               appointment_time, reason, notes, status)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (self.__patient_id, self.__doctor_id, self.__appointment_date,
             self.__appointment_time, self.__reason, self.__notes, self.__status)
        )
        if appt_id:
            self._id = appt_id
            return True
        return False

    def cancel(self) -> bool:
        self.status = "Cancelled"
        return True

    def complete(self) -> bool:
        self.status = "Completed"
        return True

    def display_info(self) -> dict:
        return {
            "Appointment ID": self._id,
            "Patient ID": self.__patient_id,
            "Doctor ID": self.__doctor_id,
            "Date": self.__appointment_date,
            "Time": self.__appointment_time,
            "Status": self.__status,
            "Reason": self.__reason,
            "Notes": self.__notes,
        }

    # ── Class Methods ─────────────────────────────────────────────────────────

    @classmethod
    def get_all(cls) -> list:
        db = DatabaseConnection()
        return db.fetch_all(
            """SELECT a.*, 
                      p.name as patient_name, 
                      d.name as doctor_name,
                      doc.specialization
               FROM appointments a
               JOIN persons p ON a.patient_id = p.id
               JOIN persons d ON a.doctor_id = d.id
               JOIN doctors doc ON a.doctor_id = doc.doctor_id
               ORDER BY a.appointment_date DESC, a.appointment_time"""
        )

    @classmethod
    def get_today(cls) -> list:
        db = DatabaseConnection()
        return db.fetch_all(
            """SELECT a.*, p.name as patient_name, d.name as doctor_name
               FROM appointments a
               JOIN persons p ON a.patient_id = p.id
               JOIN persons d ON a.doctor_id = d.id
               WHERE a.appointment_date = CURDATE()
               ORDER BY a.appointment_time"""
        )

    @staticmethod
    def count_today() -> int:
        db = DatabaseConnection()
        result = db.fetch_one(
            "SELECT COUNT(*) as cnt FROM appointments WHERE appointment_date = CURDATE()"
        )
        return result["cnt"] if result else 0

    def __str__(self):
        return (f"[Appointment #{self._id}] "
                f"Patient {self.__patient_id} → Doctor {self.__doctor_id} | "
                f"{self.__appointment_date} {self.__appointment_time} | {self.__status}")


# ─────────────────────────────────────────────────────────────────────────────

class MedicalRecord:
    """
    Represents a medical record after a visit.
    OOP Concept: Encapsulation, Composition
    """

    RECORD_TYPES = ["OPD", "IPD", "Emergency"]

    def __init__(self, patient_id: int, doctor_id: int,
                 diagnosis: str, visit_date: str,
                 prescription: str = "", treatment_plan: str = "",
                 follow_up_date: str = None, record_type: str = "OPD"):
        self.__patient_id = patient_id
        self.__doctor_id = doctor_id
        self.__diagnosis = diagnosis
        self.__prescription = prescription
        self.__treatment_plan = treatment_plan
        self.__visit_date = visit_date
        self.__follow_up_date = follow_up_date
        self.__record_type = record_type
        self._id = None

    @property
    def id(self):
        return self._id

    @property
    def diagnosis(self):
        return self.__diagnosis

    @property
    def prescription(self):
        return self.__prescription

    @property
    def record_type(self):
        return self.__record_type

    def save(self) -> bool:
        db = DatabaseConnection()
        record_id = db.execute_query(
            """INSERT INTO medical_records (patient_id, doctor_id, diagnosis, prescription,
               treatment_plan, visit_date, follow_up_date, record_type)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            (self.__patient_id, self.__doctor_id, self.__diagnosis,
             self.__prescription, self.__treatment_plan,
             self.__visit_date, self.__follow_up_date, self.__record_type)
        )
        if record_id:
            self._id = record_id
            return True
        return False

    def display_info(self) -> dict:
        return {
            "Record ID": self._id,
            "Patient ID": self.__patient_id,
            "Doctor ID": self.__doctor_id,
            "Type": self.__record_type,
            "Diagnosis": self.__diagnosis,
            "Prescription": self.__prescription,
            "Treatment Plan": self.__treatment_plan,
            "Visit Date": self.__visit_date,
            "Follow-up Date": self.__follow_up_date,
        }

    @classmethod
    def get_for_patient(cls, patient_id: int) -> list:
        db = DatabaseConnection()
        return db.fetch_all(
            """SELECT mr.*, p.name as doctor_name
               FROM medical_records mr
               JOIN persons p ON mr.doctor_id = p.id
               WHERE mr.patient_id = %s
               ORDER BY mr.visit_date DESC""",
            (patient_id,)
        )

    def __str__(self):
        return f"[MedRecord #{self._id}] Patient {self.__patient_id} | {self.__record_type} | {self.__visit_date}"
