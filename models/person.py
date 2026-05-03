"""
models/person.py
Abstract base class for all people in the hospital system.
OOP Concepts: Abstraction, Encapsulation, Abstract Methods
"""

from abc import ABC, abstractmethod
from datetime import datetime


class Person(ABC):
    """
    Abstract base class representing any person in the hospital.
    OOP Concepts: Abstraction (ABC), Encapsulation (private attributes with properties)
    """

    def __init__(self, name: str, age: int, gender: str, phone: str = "", email: str = "", address: str = ""):
        # Encapsulated (private) attributes
        self.__name = name
        self.__age = age
        self.__gender = gender
        self.__phone = phone
        self.__email = email
        self.__address = address
        self._id = None  # Set after DB insert (protected)
        self._created_at = datetime.now()

    # ── Properties (Encapsulation) ──────────────────────────────────────────

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, value):
        if value and value > 0:
            self._id = value

    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value):
        if not value.strip():
            raise ValueError("Name cannot be empty.")
        self.__name = value.strip().title()

    @property
    def age(self):
        return self.__age

    @age.setter
    def age(self, value):
        if not (0 < value < 150):
            raise ValueError("Age must be between 1 and 149.")
        self.__age = value

    @property
    def gender(self):
        return self.__gender

    @gender.setter
    def gender(self, value):
        allowed = ["Male", "Female", "Other"]
        if value not in allowed:
            raise ValueError(f"Gender must be one of {allowed}")
        self.__gender = value

    @property
    def phone(self):
        return self.__phone

    @phone.setter
    def phone(self, value):
        self.__phone = value

    @property
    def email(self):
        return self.__email

    @email.setter
    def email(self, value):
        self.__email = value

    @property
    def address(self):
        return self.__address

    @address.setter
    def address(self, value):
        self.__address = value

    # ── Abstract Methods (must be implemented in subclasses) ─────────────────

    @abstractmethod
    def get_role(self) -> str:
        """Return the role of the person."""
        pass

    @abstractmethod
    def save(self) -> bool:
        """Persist the person to the database."""
        pass

    @abstractmethod
    def display_info(self) -> dict:
        """Return a dict of all relevant info for display."""
        pass

    # ── Concrete Methods ─────────────────────────────────────────────────────

    def get_basic_info(self) -> dict:
        """Return basic personal info shared by all subclasses."""
        return {
            "ID": self._id,
            "Name": self.__name,
            "Age": self.__age,
            "Gender": self.__gender,
            "Phone": self.__phone,
            "Email": self.__email,
            "Address": self.__address,
            "Role": self.get_role(),
        }

    def __str__(self):
        return f"[{self.get_role()}] {self.__name} (ID: {self._id}, Age: {self.__age})"

    def __repr__(self):
        return f"{self.__class__.__name__}(id={self._id}, name='{self.__name}')"

    def __eq__(self, other):
        if isinstance(other, Person):
            return self._id == other._id
        return False

    def __hash__(self):
        return hash(self._id)
