"""
models/staff.py
Nurse and Admin classes — both inherit from Person.
OOP Concepts: Inheritance, Polymorphism, Encapsulation, Method Overriding
"""

import hashlib
from models.person import Person
from database.db_config import DatabaseConnection


class Nurse(Person):
    """
    Represents a nurse.
    OOP Concept: Inheritance, Polymorphism
    """

    VALID_SHIFTS = ["Morning", "Afternoon", "Night"]

    def __init__(self, name, age, gender, phone="", email="", address="",
                 department="", shift="Morning", assigned_ward=""):
        super().__init__(name, age, gender, phone, email, address)
        self.__department = department
        self.__shift = self._validate_shift(shift)
        self.__assigned_ward = assigned_ward

    def _validate_shift(self, shift):
        if shift not in self.VALID_SHIFTS:
            raise ValueError(f"Shift must be one of {self.VALID_SHIFTS}")
        return shift

    @property
    def department(self):
        return self.__department

    @property
    def shift(self):
        return self.__shift

    @shift.setter
    def shift(self, value):
        self.__shift = self._validate_shift(value)

    @property
    def assigned_ward(self):
        return self.__assigned_ward

    # ── Abstract Implementations ──────────────────────────────────────────────

    def get_role(self) -> str:
        return "Nurse"

    def save(self) -> bool:
        db = DatabaseConnection()
        info = self.get_basic_info()
        person_id = db.execute_query(
            "INSERT INTO persons (name, age, gender, phone, email, address, person_type) VALUES (%s,%s,%s,%s,%s,%s,'Nurse')",
            (info["Name"], info["Age"], info["Gender"], info["Phone"], info["Email"], info["Address"])
        )
        if not person_id:
            return False
        self.id = person_id
        result = db.execute_query(
            "INSERT INTO nurses (nurse_id, department, shift, assigned_ward) VALUES (%s,%s,%s,%s)",
            (person_id, self.__department, self.__shift, self.__assigned_ward)
        )
        return result is not None

    def display_info(self) -> dict:
        info = self.get_basic_info()
        info.update({
            "Department": self.__department,
            "Shift": self.__shift,
            "Assigned Ward": self.__assigned_ward,
        })
        return info

    # ── Class/Static Methods ──────────────────────────────────────────────────

    @classmethod
    def get_all(cls) -> list:
        db = DatabaseConnection()
        return db.fetch_all(
            """SELECT p.*, n.department, n.shift, n.assigned_ward
               FROM persons p JOIN nurses n ON p.id = n.nurse_id
               ORDER BY p.name"""
        )

    @staticmethod
    def count_total() -> int:
        db = DatabaseConnection()
        result = db.fetch_one("SELECT COUNT(*) as cnt FROM nurses")
        return result["cnt"] if result else 0

    def __str__(self):
        return f"[Nurse] {self.name} | {self.__department} | Shift: {self.__shift}"


# ─────────────────────────────────────────────────────────────────────────────

class Admin(Person):
    """
    Represents a system administrator.
    OOP Concept: Inheritance, Encapsulation (password hashing)
    """

    def __init__(self, name, age, gender, phone="", email="", address="",
                 username="", password="", access_level="Regular"):
        super().__init__(name, age, gender, phone, email, address)
        self.__username = username
        self.__password_hash = self._hash_password(password) if password else ""
        self.__access_level = access_level

    @staticmethod
    def _hash_password(password: str) -> str:
        """Hash password using SHA-256."""
        return hashlib.sha256(password.encode()).hexdigest()

    @property
    def username(self):
        return self.__username

    @property
    def access_level(self):
        return self.__access_level

    def verify_password(self, password: str) -> bool:
        """Check if a given password matches the stored hash."""
        return self.__password_hash == self._hash_password(password)

    def change_password(self, old_password: str, new_password: str) -> bool:
        if not self.verify_password(old_password):
            print("Old password is incorrect.")
            return False
        self.__password_hash = self._hash_password(new_password)
        db = DatabaseConnection()
        db.execute_query(
            "UPDATE admins SET password_hash = %s WHERE admin_id = %s",
            (self.__password_hash, self._id)
        )
        print("Password updated successfully.")
        return True

    # ── Abstract Implementations ──────────────────────────────────────────────

    def get_role(self) -> str:
        return "Admin"

    def save(self) -> bool:
        db = DatabaseConnection()
        info = self.get_basic_info()
        person_id = db.execute_query(
            "INSERT INTO persons (name, age, gender, phone, email, address, person_type) VALUES (%s,%s,%s,%s,%s,%s,'Admin')",
            (info["Name"], info["Age"], info["Gender"], info["Phone"], info["Email"], info["Address"])
        )
        if not person_id:
            return False
        self.id = person_id
        result = db.execute_query(
            "INSERT INTO admins (admin_id, username, password_hash, access_level) VALUES (%s,%s,%s,%s)",
            (person_id, self.__username, self.__password_hash, self.__access_level)
        )
        return result is not None

    def display_info(self) -> dict:
        info = self.get_basic_info()
        info.update({
            "Username": self.__username,
            "Access Level": self.__access_level,
        })
        return info

    # ── Class/Static Methods ──────────────────────────────────────────────────

    @classmethod
    def login(cls, username: str, password: str):
        """
        Attempt to log in as admin. Returns Admin object or None.
        OOP Concept: Class method as Factory / Authentication
        """
        db = DatabaseConnection()
        row = db.fetch_one(
            """SELECT p.*, a.username, a.password_hash, a.access_level
               FROM persons p JOIN admins a ON p.id = a.admin_id
               WHERE a.username = %s""",
            (username,)
        )
        if not row:
            return None

        hashed = hashlib.sha256(password.encode()).hexdigest()
        if row["password_hash"] != hashed:
            return None

        admin = cls(
            name=row["name"], age=row["age"], gender=row["gender"],
            phone=row["phone"], email=row["email"], address=row["address"],
            username=row["username"], access_level=row["access_level"]
        )
        admin.id = row["id"]
        admin._Admin__password_hash = row["password_hash"]
        return admin

    @staticmethod
    def count_total() -> int:
        db = DatabaseConnection()
        result = db.fetch_one("SELECT COUNT(*) as cnt FROM admins")
        return result["cnt"] if result else 0

    def __str__(self):
        return f"[Admin] {self.name} | @{self.__username} | {self.__access_level}"
