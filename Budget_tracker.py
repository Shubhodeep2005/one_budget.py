import json
from datetime import datetime
from pathlib import Path


# Relative path for storing transaction data.
DATA_FILE = Path("budget_data.json")


class BudgetTracker:
    def __init__(self):
        self.transactions = []
        self.load_data()

    
    # Load saved transactions from JSON file
    
    def load_data(self):
        if not DATA_FILE.exists():
            self.transactions = []
            return

        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                self.transactions = json.load(file)

        except (json.JSONDecodeError, OSError):
            print("Warning: Could not load saved data.")
            self.transactions = []

    
    # Save transactions to JSON file
    
    def save_data(self):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as file:
                json.dump(self.transactions, file, indent=4)

        except OSError:
            print("Error: Could not save data.")

    
    # Generate the next transaction ID
    
    def get_next_id(self):
        if not self.transactions:
            return 1

        return max(
            transaction["id"]
            for transaction in self.transactions
        ) + 1

    
    # Get a valid amount from user
    
    def get_amount(self):
        while True:
            amount_input = input("Amount: ").strip()

            if not amount_input:
                print("Amount cannot be blank.")
                continue

            try:
                amount = float(amount_input)

                if amount <= 0:
                    print("Amount must be greater than 0.")
                    continue

                return amount

            except ValueError:
                print("Invalid amount. Please enter a number.")

    
    # Get a valid date from user
    
    def get_date(self):
        today = datetime.today().strftime("%Y-%m-%d")

        while True:
            date_input = input(
                f"Date (YYYY-MM-DD) [{today}]: "
            ).strip()

            # If user presses Enter, use today's date.
            if not date_input:
                return today

            try:
                date_object = datetime.strptime(
                    date_input,
                    "%Y-%m-%d"
                )

                return date_object.strftime("%Y-%m-%d")

            except ValueError:
                print(
                    "Invalid date. Please use YYYY-MM-DD."
                )

    
    # Add a new transaction
    
    def add_transaction(self):
        print("\n--- Add Transaction ---")

        # Get transaction type
        while True:
            transaction_type = input(
                "Type (income/expense): "
            ).strip().lower()

            if transaction_type in ["income", "expense"]:
                break

            print(
                "Invalid type. Please enter "
                "'income' or 'expense'."
            )

        # Get amount
        amount = self.get_amount()

        # Get category
        while True:
            category = input("Category: ").strip()

            if category:
                break

            print("Category cannot be blank.")

        # Get date
        date = self.get_date()

        # Note is optional
        note = input("Note (optional): ").strip()

        # Create transaction dictionary
        transaction = {
            "id": self.get_next_id(),
            "type": transaction_type,
            "amount": amount,
            "category": category,
            "date": date,
            "note": note
        }

        # Add transaction to list
        self.transactions.append(transaction)

        # Save immediately
        self.save_data()

        print("Transaction added and saved.")

    
    # Calculate total income, expenses and balance
    
    def calculate_summary(self):
        total_income = 0
        total_expenses = 0

        for transaction in self.transactions:

            if transaction["type"] == "income":
                total_income += transaction["amount"]

            elif transaction["type"] == "expense":
                total_expenses += transaction["amount"]

        net_balance = total_income - total_expenses

        return total_income, total_expenses, net_balance

    
    # Display summary
    
    def view_summary(self):
        total_income, total_expenses, net_balance = (
            self.calculate_summary()
        )

        print("\n--- Summary ---")

        print(
            f"Total Income:   ₹{total_income:.2f}"
        )

        print(
            f"Total Expenses: ₹{total_expenses:.2f}"
        )

        if net_balance < 0:
            print(
                f"Net Balance:    -₹{abs(net_balance):.2f}"
            )
        else:
            print(
                f"Net Balance:    ₹{net_balance:.2f}"
            )

    
    # View income and expenses by category
    
    def view_by_category(self):

        if not self.transactions:
            print("\nNo transactions found.")
            return

        category_data = {}

        for transaction in self.transactions:

            category = transaction["category"]
            transaction_type = transaction["type"]
            amount = transaction["amount"]

            if category not in category_data:
                category_data[category] = {
                    "income": 0,
                    "expense": 0
                }

            category_data[category][transaction_type] += amount

        print("\n--- By Category ---")

        for category, data in category_data.items():

            print(f"\nCategory: {category}")

            print(
                f"  Income:  ₹{data['income']:.2f}"
            )

            print(
                f"  Expense: ₹{data['expense']:.2f}"
            )

   
    # Display all transactions
   
    def display_transactions(self):

        if not self.transactions:
            print("\nNo transactions found.")
            return False

        print("\n--- Transactions ---")

        for transaction in self.transactions:

            print(
                f"ID: {transaction['id']} | "
                f"Date: {transaction['date']} | "
                f"Type: {transaction['type'].capitalize()} | "
                f"Amount: ₹{transaction['amount']:.2f} | "
                f"Category: {transaction['category']} | "
                f"Note: {transaction['note']}"
            )

        return True

   
    # Find transaction by ID
   
    def get_transaction_by_id(self, transaction_id):

        for transaction in self.transactions:

            if transaction["id"] == transaction_id:
                return transaction

        return None

    
    # Get transaction ID from user
    
    def get_transaction_id(self):

        while True:

            value = input(
                "Enter transaction ID: "
            ).strip()

            try:
                transaction_id = int(value)

                if transaction_id <= 0:
                    print(
                        "ID must be a positive number."
                    )
                    continue

                return transaction_id

            except ValueError:
                print(
                    "Please enter a valid transaction ID."
                )

    
    # Delete transaction
    
    def delete_transaction(self):

        if not self.display_transactions():
            return

        transaction_id = self.get_transaction_id()

        transaction = self.get_transaction_by_id(
            transaction_id
        )

        if transaction is None:
            print("Transaction not found.")
            return

        # Ask for confirmation
        confirmation = input(
            "Are you sure you want to delete this "
            "transaction? (y/n): "
        ).strip().lower()

        if confirmation != "y":
            print("Deletion cancelled.")
            return

        self.transactions.remove(transaction)

        self.save_data()

        print("Transaction deleted and changes saved.")

    
    # Edit transaction
    
    def edit_transaction(self):

        if not self.display_transactions():
            return

        transaction_id = self.get_transaction_id()

        transaction = self.get_transaction_by_id(
            transaction_id
        )

        if transaction is None:
            print("Transaction not found.")
            return

        print(
            "\nPress Enter to keep the existing value."
        )

    
        # Edit transaction type
    
        while True:

            new_type = input(
                f"Type [{transaction['type']}]: "
            ).strip().lower()

            if not new_type:
                break

            if new_type in ["income", "expense"]:
                transaction["type"] = new_type
                break

            print(
                "Please enter 'income' or 'expense'."
            )

    
        # Edit amount
    
        while True:

            new_amount = input(
                f"Amount [{transaction['amount']}]: "
            ).strip()

            if not new_amount:
                break

            try:
                new_amount = float(new_amount)

                if new_amount <= 0:
                    print(
                        "Amount must be greater than 0."
                    )
                    continue

                transaction["amount"] = new_amount
                break

            except ValueError:
                print(
                    "Invalid amount. Please enter a number."
                )

       
        # Edit category
       
        new_category = input(
            f"Category [{transaction['category']}]: "
        ).strip()

        if new_category:
            transaction["category"] = new_category

       
        # Edit date
       
        while True:

            new_date = input(
                f"Date [{transaction['date']}]: "
            ).strip()

            if not new_date:
                break

            try:
                date_object = datetime.strptime(
                    new_date,
                    "%Y-%m-%d"
                )

                transaction["date"] = (
                    date_object.strftime("%Y-%m-%d")
                )

                break

            except ValueError:
                print(
                    "Invalid date. Please use YYYY-MM-DD."
                )

       
        # Edit note
       
        new_note = input(
            f"Note [{transaction['note']}]: "
        ).strip()

        if new_note:
            transaction["note"] = new_note

        # Save updated transaction
        self.save_data()

        print("Transaction updated and saved.")



# Display Main Menu

def display_menu():

    print("\n1. Add transaction")
    print("2. View summary")
    print("3. View by category")
    print("4. Delete transaction")
    print("5. Edit transaction")
    print("6. Exit")


def main():

    tracker = BudgetTracker()

    print("Welcome to Budget Tracker!")

    while True:

        display_menu()

        choice = input("> ").strip()

        if choice == "1":
            tracker.add_transaction()

        elif choice == "2":
            tracker.view_summary()

        elif choice == "3":
            tracker.view_by_category()

        elif choice == "4":
            tracker.delete_transaction()

        elif choice == "5":
            tracker.edit_transaction()

        elif choice == "6":
            print(
                "Thank you for using Budget Tracker!"
            )
            break

        else:
            print(
                "Invalid choice. Please select a number "
                "between 1 and 6."
            )


if __name__ == "__main__":
    main()