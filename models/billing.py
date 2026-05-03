"""
models/billing.py
Billing, Ward, and Admission classes.
OOP Concepts: Encapsulation, Composition, Operator Overloading
"""

from database.db_config import DatabaseConnection


class Bill:
    """
    Represents a billing record for a patient.
    OOP Concept: Encapsulation, Operator Overloading
    """

    PAYMENT_STATUSES = ["Pending", "Paid", "Partial", "Waived"]
    PAYMENT_METHODS = ["Cash", "Card", "Insurance", "Online"]

    def __init__(self, patient_id: int, amount: float,
                 description: str, billing_date: str,
                 appointment_id: int = None,
                 payment_status: str = "Pending",
                 payment_method: str = "Cash"):
        self.__patient_id = patient_id
        self.__amount = amount
        self.__description = description
        self.__billing_date = billing_date
        self.__appointment_id = appointment_id
        self.__payment_status = payment_status
        self.__payment_method = payment_method
        self._id = None

    # ── Properties ───────────────────────────────────────────────────────────

    @property
    def id(self):
        return self._id

    @property
    def amount(self):
        return self.__amount

    @amount.setter
    def amount(self, value):
        if value < 0:
            raise ValueError("Amount cannot be negative.")
        self.__amount = value

    @property
    def payment_status(self):
        return self.__payment_status

    @payment_status.setter
    def payment_status(self, value):
        if value not in self.PAYMENT_STATUSES:
            raise ValueError(f"Invalid status. Use: {self.PAYMENT_STATUSES}")
        self.__payment_status = value
        if self._id:
            DatabaseConnection().execute_query(
                "UPDATE billing SET payment_status=%s WHERE id=%s",
                (value, self._id)
            )

    @property
    def patient_id(self):
        return self.__patient_id

    # ── Operator Overloading ──────────────────────────────────────────────────

    def __add__(self, other):
        """Add two Bill amounts together (for total calculation)."""
        if isinstance(other, Bill):
            return self.__amount + other.__amount
        return self.__amount + other

    def __lt__(self, other):
        if isinstance(other, Bill):
            return self.__amount < other.amount
        return NotImplemented

    def __eq__(self, other):
        if isinstance(other, Bill):
            return self._id == other._id
        return False

    # ── Core Methods ──────────────────────────────────────────────────────────

    def save(self) -> bool:
        db = DatabaseConnection()
        bill_id = db.execute_query(
            """INSERT INTO billing (patient_id, appointment_id, amount, description,
               payment_status, payment_method, billing_date)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (self.__patient_id, self.__appointment_id, self.__amount,
             self.__description, self.__payment_status,
             self.__payment_method, self.__billing_date)
        )
        if bill_id:
            self._id = bill_id
            return True
        return False

    def mark_paid(self, method: str = "Cash") -> bool:
        if method not in self.PAYMENT_METHODS:
            raise ValueError(f"Invalid method. Use: {self.PAYMENT_METHODS}")
        self.__payment_method = method
        self.__payment_status = "Paid"
        db = DatabaseConnection()
        db.execute_query(
            "UPDATE billing SET payment_status='Paid', payment_method=%s WHERE id=%s",
            (method, self._id)
        )
        return True

    def apply_discount(self, percent: float):
        """Apply a percentage discount to the bill."""
        if not (0 < percent <= 100):
            raise ValueError("Discount must be between 0 and 100.")
        discount = self.__amount * (percent / 100)
        self.__amount -= discount
        db = DatabaseConnection()
        db.execute_query(
            "UPDATE billing SET amount=%s WHERE id=%s",
            (self.__amount, self._id)
        )
        print(f"Discount of {percent}% applied. New amount: BDT {self.__amount:.2f}")

    def display_info(self) -> dict:
        return {
            "Bill ID": self._id,
            "Patient ID": self.__patient_id,
            "Amount": f"BDT {self.__amount:.2f}",
            "Description": self.__description,
            "Status": self.__payment_status,
            "Method": self.__payment_method,
            "Date": self.__billing_date,
        }

    # ── Class/Static Methods ──────────────────────────────────────────────────

    @classmethod
    def get_for_patient(cls, patient_id: int) -> list:
        db = DatabaseConnection()
        return db.fetch_all(
            "SELECT * FROM billing WHERE patient_id = %s ORDER BY billing_date DESC",
            (patient_id,)
        )

    @staticmethod
    def get_total_revenue() -> float:
        db = DatabaseConnection()
        result = db.fetch_one(
            "SELECT SUM(amount) as total FROM billing WHERE payment_status='Paid'"
        )
        return float(result["total"] or 0) if result else 0.0

    @staticmethod
    def get_pending_count() -> int:
        db = DatabaseConnection()
        result = db.fetch_one(
            "SELECT COUNT(*) as cnt FROM billing WHERE payment_status='Pending'"
        )
        return result["cnt"] if result else 0

    def __str__(self):
        return f"[Bill #{self._id}] Patient {self.__patient_id} | BDT {self.__amount:.2f} | {self.__payment_status}"


# ─────────────────────────────────────────────────────────────────────────────

class Ward:
    """
    Represents a hospital ward.
    OOP Concept: Encapsulation, Composition
    """

    WARD_TYPES = ["General", "ICU", "Emergency", "Pediatric", "Maternity"]

    def __init__(self, ward_name: str, ward_type: str, total_beds: int, floor_number: int = 1):
        self.__ward_name = ward_name
        self.__ward_type = ward_type
        self.__total_beds = total_beds
        self.__occupied_beds = 0
        self.__floor_number = floor_number
        self._id = None

    @property
    def id(self):
        return self._id

    @property
    def ward_name(self):
        return self.__ward_name

    @property
    def ward_type(self):
        return self.__ward_type

    @property
    def available_beds(self):
        return self.__total_beds - self.__occupied_beds

    @property
    def is_full(self):
        return self.__occupied_beds >= self.__total_beds

    def save(self) -> bool:
        db = DatabaseConnection()
        ward_id = db.execute_query(
            "INSERT INTO wards (ward_name, ward_type, total_beds, floor_number) VALUES (%s,%s,%s,%s)",
            (self.__ward_name, self.__ward_type, self.__total_beds, self.__floor_number)
        )
        if ward_id:
            self._id = ward_id
            return True
        return False

    def occupy_bed(self):
        if self.is_full:
            raise Exception(f"Ward '{self.__ward_name}' is full!")
        self.__occupied_beds += 1
        DatabaseConnection().execute_query(
            "UPDATE wards SET occupied_beds = occupied_beds + 1 WHERE id = %s", (self._id,)
        )

    def free_bed(self):
        if self.__occupied_beds > 0:
            self.__occupied_beds -= 1
            DatabaseConnection().execute_query(
                "UPDATE wards SET occupied_beds = occupied_beds - 1 WHERE id = %s", (self._id,)
            )

    def display_info(self) -> dict:
        return {
            "Ward ID": self._id,
            "Name": self.__ward_name,
            "Type": self.__ward_type,
            "Total Beds": self.__total_beds,
            "Occupied": self.__occupied_beds,
            "Available": self.available_beds,
            "Floor": self.__floor_number,
            "Status": "FULL" if self.is_full else "Available",
        }

    @classmethod
    def get_all(cls) -> list:
        db = DatabaseConnection()
        return db.fetch_all("SELECT * FROM wards ORDER BY floor_number, ward_name")

    @classmethod
    def get_available(cls) -> list:
        db = DatabaseConnection()
        return db.fetch_all(
            "SELECT * FROM wards WHERE occupied_beds < total_beds ORDER BY ward_type"
        )

    def __str__(self):
        return f"[Ward] {self.__ward_name} ({self.__ward_type}) | Beds: {self.__occupied_beds}/{self.__total_beds}"
