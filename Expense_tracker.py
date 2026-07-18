"""
Expense Tracker CLI
--------------------
A simple command-line application to track daily expenses,
categorize them, and view summary reports.

Usage:
    python expense_tracker.py add --amount 250 --category food --note "Lunch"
    python expense_tracker.py list
    python expense_tracker.py summary
    python expense_tracker.py delete --id 3
"""

import argparse
import json
import os
from datetime import datetime

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expenses.json")


def load_expenses():
    """Load expenses from the JSON data file. Returns an empty list if file doesn't exist."""
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_expenses(expenses):
    """Save the list of expenses back to the JSON data file."""
    with open(DATA_FILE, "w") as f:
        json.dump(expenses, f, indent=4)


def get_next_id(expenses):
    """Generate the next available ID for a new expense."""
    if not expenses:
        return 1
    return max(exp["id"] for exp in expenses) + 1


def add_expense(args):
    """Add a new expense entry."""
    expenses = load_expenses()
    new_expense = {
        "id": get_next_id(expenses),
        "amount": args.amount,
        "category": args.category.lower(),
        "note": args.note or "",
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    expenses.append(new_expense)
    save_expenses(expenses)
    print(f"✅ Added expense #{new_expense['id']}: ₹{args.amount} on {args.category}")


def list_expenses(args):
    """List all recorded expenses, optionally filtered by category."""
    expenses = load_expenses()

    if args.category:
        expenses = [e for e in expenses if e["category"] == args.category.lower()]

    if not expenses:
        print("No expenses found.")
        return

    print(f"\n{'ID':<5}{'Date':<20}{'Category':<15}{'Amount':<10}{'Note'}")
    print("-" * 70)
    for e in expenses:
        print(f"{e['id']:<5}{e['date']:<20}{e['category']:<15}{e['amount']:<10}{e['note']}")
    print()


def delete_expense(args):
    """Delete an expense by its ID."""
    expenses = load_expenses()
    filtered = [e for e in expenses if e["id"] != args.id]

    if len(filtered) == len(expenses):
        print(f"❌ No expense found with ID {args.id}")
        return

    save_expenses(filtered)
    print(f"🗑️  Deleted expense #{args.id}")


def summary(args):
    """Print a summary of total spend and spend by category."""
    expenses = load_expenses()

    if not expenses:
        print("No expenses recorded yet.")
        return

    total = sum(e["amount"] for e in expenses)
    by_category = {}
    for e in expenses:
        by_category[e["category"]] = by_category.get(e["category"], 0) + e["amount"]

    print("\n📊 Expense Summary")
    print("-" * 30)
    for category, amount in sorted(by_category.items(), key=lambda x: -x[1]):
        percentage = (amount / total) * 100
        print(f"{category:<15} ₹{amount:<10.2f} ({percentage:.1f}%)")
    print("-" * 30)
    print(f"{'TOTAL':<15} ₹{total:.2f}\n")


def build_parser():
    """Build the argument parser with all subcommands."""
    parser = argparse.ArgumentParser(description="Track and manage your expenses from the CLI.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Add a new expense")
    add_parser.add_argument("--amount", type=float, required=True, help="Amount spent")
    add_parser.add_argument("--category", type=str, required=True, help="Expense category")
    add_parser.add_argument("--note", type=str, help="Optional note")
    add_parser.set_defaults(func=add_expense)

    list_parser = subparsers.add_parser("list", help="List all expenses")
    list_parser.add_argument("--category", type=str, help="Filter by category")
    list_parser.set_defaults(func=list_expenses)

    delete_parser = subparsers.add_parser("delete", help="Delete an expense by ID")
    delete_parser.add_argument("--id", type=int, required=True, help="ID of expense to delete")
    delete_parser.set_defaults(func=delete_expense)

    summary_parser = subparsers.add_parser("summary", help="Show spending summary by category")
    summary_parser.set_defaults(func=summary)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()