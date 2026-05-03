"""
database/db_config.py
Handles MySQL connection using Singleton pattern.
OOP Concepts: Singleton, Encapsulation
"""

import mysql.connector
from mysql.connector import Error


class DatabaseConnection:
    """
    Singleton class for managing a single MySQL connection instance.
    OOP Concept: Singleton Design Pattern, Encapsulation
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
            cls._instance._connection = None
        return cls._instance

    def connect(self, host="localhost", user="root", password="your_password", database="hospital_db"):
        """Establish database connection."""
        try:
            self._connection = mysql.connector.connect(
                host=host,
                user=user,
                password=password,
                database=database
            )
            if self._connection.is_connected():
                print(f"[DB] Connected to MySQL — Database: {database}")
        except Error as e:
            print(f"[DB ERROR] {e}")
            self._connection = None

    def get_connection(self):
        return self._connection

    def close(self):
        if self._connection and self._connection.is_connected():
            self._connection.close()
            print("[DB] Connection closed.")

    def execute_query(self, query, params=None):
        """Execute INSERT / UPDATE / DELETE queries."""
        try:
            cursor = self._connection.cursor()
            cursor.execute(query, params or ())
            self._connection.commit()
            return cursor.lastrowid
        except Error as e:
            print(f"[QUERY ERROR] {e}")
            return None

    def fetch_all(self, query, params=None):
        """Execute SELECT and return all rows."""
        try:
            cursor = self._connection.cursor(dictionary=True)
            cursor.execute(query, params or ())
            return cursor.fetchall()
        except Error as e:
            print(f"[FETCH ERROR] {e}")
            return []

    def fetch_one(self, query, params=None):
        """Execute SELECT and return one row."""
        try:
            cursor = self._connection.cursor(dictionary=True)
            cursor.execute(query, params or ())
            return cursor.fetchone()
        except Error as e:
            print(f"[FETCH ERROR] {e}")
            return None
