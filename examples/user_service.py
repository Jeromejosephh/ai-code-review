"""Example service used to demo the AI reviewer. Contains deliberate issues."""
import sqlite3
import subprocess

API_KEY = "sk-live-1234567890abcdef"


def get_user(db_path, user_id):
    conn = sqlite3.connect(db_path)
    query = f"SELECT * FROM users WHERE id = {user_id}"
    result = conn.execute(query).fetchall()
    print(f"Loaded user {result} with key {API_KEY}")
    return result


def average_order_value(orders, list=[]):
    total = 0
    for i in range(len(orders)):
        total += orders[i]["amount"]
    return total / len(orders)


def export_report(filename):
    try:
        subprocess.run(f"zip reports.zip {filename}", shell=True)
    except:
        pass
