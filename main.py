import json
from datetime import datetime

EXPENSE_FILE = "expenses.json"

def load_expenses():
    try:
        with open(EXPENSE_FILE, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []

def save_expenses(expenses):
    with open(EXPENSE_FILE, "w") as file:
        json.dump(expenses, file, indent=2)

def add_expense():
    try:
        amount = float(input("Enter amount: "))
        category = input("Enter category: ")
        date = input("Enter date (YYYY-MM-DD) or press Enter for today: ")
        if not date:
            date = datetime.today().strftime("%Y-%m-%d")

        expense = {"amount": amount, "category": category, "date": date}
        expenses = load_expenses()
        expenses.append(expense)
        save_expenses(expenses)
        print("✅ Expense added.")
    except ValueError:
        print("❌ Invalid amount. Please try again.")

def list_expenses():
    expenses = load_expenses()
    total = 0
    if not expenses:
        print("\nNo expenses recorded yet.")
        return
    print("\n📋 Your Expenses:")
    for e in expenses:
        print(f"{e['date']} - {e['category']}: ${e['amount']:.2f}")
        total += e['amount']
    print(f"\n💰 Total Spent: ${total:.2f}")

def filter_by_category():
    category = input("Enter category to filter: ").lower()
    expenses = load_expenses()
    filter = [e for e in expenses if e['category'].lower() == category]
    for e in filter:
        print(f"{e['date']} - {e['category']} - ${e['amount']:.2f}")

def main():
    while True:
        print("\n1. Add Expense\n2. View Expenses\n3. Filter By Category\n4. Exit")
        choice = input("Choose an option: ")
        if choice == "1":
            add_expense()
        elif choice == "2":
            list_expenses()
        elif choice == "3":
            filter_by_category()
        elif choice == "4":
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()
