# 🏥 Smart Hospital Management System
**Python OOP + MySQL | Full Project**

---

## 📌 Project Idea

A **Smart Hospital Management System** that manages patients, doctors, nurses, appointments, medical records, billing, and ward occupancy — all built on a clean, layered OOP architecture connected to MySQL.

This is NOT a generic CRUD app. Every design decision here is intentional to demonstrate OOP principles clearly and practically.

---

## 🗂️ Project Structure

```
hospital_system/
│
├── main.py                  ← CLI entry point (menu-driven)
├── seed_data.py             ← Populate DB with sample data
├── requirements.txt
│
├── database/
│   ├── __init__.py
│   ├── db_config.py         ← Singleton DB connection
│   └── schema.py            ← MySQL schema (run once)
│
├── models/
│   ├── __init__.py
│   ├── person.py            ← Abstract base class (ABC)
│   ├── patient.py           ← Inherits Person
│   ├── doctor.py            ← Inherits Person
│   ├── staff.py             ← Nurse + Admin (both inherit Person)
│   ├── appointment.py       ← Appointment + MedicalRecord
│   └── billing.py           ← Bill + Ward
│
└── utils/
    ├── __init__.py
    └── helpers.py           ← Validator, Formatter, ReportGenerator
```

---

## 🎯 OOP Concepts — Where Each One Appears

| OOP Concept | Where Used | How |
|---|---|---|
| **Class & Object** | Every file | All entities (Patient, Doctor, Bill…) are classes |
| **Encapsulation** | `person.py`, `patient.py`, `doctor.py`, `staff.py`, `billing.py` | Private `__attributes` with `@property` getters/setters |
| **Abstraction** | `person.py` | `Person` is an `ABC` with `@abstractmethod` |
| **Inheritance** | `patient.py`, `doctor.py`, `staff.py` | All inherit from `Person` |
| **Polymorphism** | `get_role()`, `display_info()`, `save()` | Each subclass returns different data from same method name |
| **Method Overriding** | `patient.py`, `doctor.py`, `staff.py` | Override `display_info()` and `save()` |
| **Constructor (`__init__`)** | Every class | Object initialization with parameters |
| **`super()`** | `patient.py`, `doctor.py`, `staff.py` | Call parent `__init__` from child |
| **Class Methods (`@classmethod`)** | `Patient.get_all()`, `Doctor.get_by_id()`, `Admin.login()` | Factory methods, DB loaders |
| **Static Methods (`@staticmethod`)** | `Patient.count_total()`, `Validator.*`, `Formatter.*` | Utility functions, no instance needed |
| **Operator Overloading** | `billing.py` — `Bill` class | `__add__`, `__lt__`, `__eq__` overloaded |
| **Magic Methods (`__dunder__`)** | `person.py`, `billing.py` | `__str__`, `__repr__`, `__eq__`, `__hash__`, `__add__` |
| **Singleton Pattern** | `db_config.py` — `DatabaseConnection` | Only one DB connection ever created |
| **Composition** | `Appointment`, `Bill`, `ReportGenerator` | Use other objects by reference (patient_id, doctor_id) |
| **Data Hiding** | All model classes | `__name`, `__password_hash`, `__amount` are truly private |
| **`@property` Decorators** | All models | Clean attribute access with validation |

---

## 🚀 Setup Instructions

### 1. Install Dependencies
```bash
pip install mysql-connector-python
```

### 2. Configure MySQL
Update the password in these files:
- `database/schema.py` → `setup_database(password="your_password")`
- `seed_data.py` → `db.connect(..., password="your_password")`
- `main.py` → `db.connect(..., password="your_password")`

### 3. Create Database & Tables
```bash
python database/schema.py
```

### 4. Seed Sample Data
```bash
python seed_data.py
```

### 5. Run the Application
```bash
python main.py
```

**Login:** `admin` / `admin123`

---

## 🧩 Database Schema

```
persons           ← Base table for all people
  ├── patients    ← patient-specific fields
  ├── doctors     ← doctor-specific fields
  ├── nurses      ← nurse-specific fields
  └── admins      ← admin credentials

appointments      ← links patients ↔ doctors
medical_records   ← diagnosis, prescription, treatment
billing           ← invoices linked to appointments
wards             ← hospital ward info
admissions        ← patient ward admissions
```

---

## 💡 Key Design Decisions

1. **`Person` as ABC** — Forces every staff/patient class to implement `get_role()`, `save()`, and `display_info()`. This is pure abstraction: you can call `person.display_info()` on ANY subclass without knowing its type.

2. **Singleton DB** — `DatabaseConnection()` always returns the same instance, preventing multiple simultaneous connections.

3. **`Admin.login()` as Class Method** — Acts as a factory: creates and returns an `Admin` object only if authentication passes. This is a classic use of `@classmethod` as a secondary constructor.

4. **`Bill.__add__`** — Operator overloading lets you sum bills naturally: `total = bill1 + bill2`.

5. **Private passwords** — `Admin.__password_hash` is never exposed. Only `verify_password()` and `change_password()` can interact with it.

---

## 📊 Features

- ✅ Patient registration & profile viewer
- ✅ Doctor management with scheduling & availability check  
- ✅ Appointment booking with conflict detection
- ✅ Medical records (OPD / IPD / Emergency)
- ✅ Billing with auto-invoice on appointment booking
- ✅ Bill discount, payment method tracking
- ✅ Ward management with bed occupancy
- ✅ Nurse management with shift assignment
- ✅ Admin login with SHA-256 password hashing
- ✅ Reports: Daily summary, Doctor performance, Revenue, Ward occupancy
