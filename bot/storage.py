

import json
import os
from datetime import datetime

# Path to the shared data file
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
DATA_FILE = os.path.join(DATA_DIR, "expenses.json")
BUDGET_FILE = os.path.join(DATA_DIR, "budgets.json")

def load_budgets():
    if not os.path.exists(BUDGET_FILE):
        return {}
    with open(BUDGET_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}

def save_budgets(budgets):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(BUDGET_FILE, "w", encoding="utf-8") as f:
        json.dump(budgets, f, indent=4, ensure_ascii=False)


def load_expenses():
    """Load all expenses from the JSON file and return as a list of dicts."""
  
    if not os.path.exists(DATA_FILE):
        return []

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
            return data
        except json.JSONDecodeError:
            
            return []


def save_expenses(expenses):
    """Save the full list of expense dicts to the JSON file."""
    os.makedirs(DATA_DIR, exist_ok=True)

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(expenses, f, indent=4, ensure_ascii=False)


def add_expense(date, person, category, amount, description=""):

    expenses = load_expenses()

    new_id = max([e.get("id", 0) for e in expenses], default=0) + 1

    new_expense = {
        "id": new_id,
        "date": date,
        "person": person,
        "category": category,
        "amount": round(amount, 2),
        "description": description
    }

    expenses.append(new_expense)
    save_expenses(expenses)

    return new_expense


def delete_expense(expense_id):
    expenses = load_expenses()
    original_length = len(expenses)
    
    try:
        expense_id = int(expense_id)
    except ValueError:
        pass

    expenses = [e for e in expenses if e.get("id") != expense_id]

    if len(expenses) < original_length:
        save_expenses(expenses)
        return True
    return False


def get_total():

    expenses = load_expenses()
    return sum(e.get("amount", 0) for e in expenses)


def get_total_by_person():
   
    expenses = load_expenses()
    totals = {}
    for e in expenses:
        person = e.get("person", "Unknown")
        totals[person] = totals.get(person, 0) + e.get("amount", 0)
    return totals


def get_total_by_category():
   
    expenses = load_expenses()
    totals = {}
    for e in expenses:
        cat = e.get("category", "Other")
        totals[cat] = totals.get(cat, 0) + e.get("amount", 0)
    return totals

def get_monthly_total():
    expenses = load_expenses()
    current_month = datetime.now().strftime("%Y-%m")
    total = 0
    for e in expenses:
        date_str = e.get("date", "")
        if date_str.startswith(current_month):
            total += e.get("amount", 0)
    return total

