"""
Database Initialization Script for Personal Expense and Budget Tracker
SESD Academic Project

Run this script to initialize MySQL database and create all tables:
    python init_db.py
"""

import sys
from app import create_app
from models import db
from database.db_helper import ensure_database_exists, seed_default_categories
from database.seed_demo_data import seed_demo_user_and_data

def init_database():
    print("=" * 60)
    print("Personal Expense and Budget Tracker - Database Setup")
    print("=" * 60)

    app = create_app()

    with app.app_context():
        uri = app.config.get('SQLALCHEMY_DATABASE_URI', '')
        if uri.startswith('mysql'):
            # Step 1: Ensure MySQL database exists
            print("[1/4] Verifying MySQL connection and database...")
            db_created, msg = ensure_database_exists(app.config)
            if not db_created:
                print(f"\n[ERROR] Could not connect to MySQL server:\n{msg}")
                print("\nPlease make sure:")
                print("1. Your MySQL server is started (e.g. Start MySQL in XAMPP or Windows Services).")
                print("2. Your database credentials in the '.env' file are correct.")
                sys.exit(1)
            print(f"      {msg}")
        else:
            print("[1/4] Initializing local database (SQLite fallback mode)...")
            print("      Local SQLite database path prepared.")

        # Step 2: Create all tables from SQLAlchemy models
        print("[2/4] Creating normalized relational database tables...")
        db.create_all()
        print("      Tables (users, categories, expenses, income, budgets) created successfully.")

        # Step 3: Seed standard default categories
        print("[3/4] Seeding default system expense and income categories...")
        seed_default_categories()
        print("      Default categories populated.")

        # Step 4: Seed sample demo data for presentation
        print("[4/4] Populating realistic demo account and transactions...")
        try:
            seed_demo_user_and_data(app)
            print("      Demo user 'alex_cs' (Password: Demo@123) is ready with sample records.")
        except Exception as e:
            print(f"      [Warning] Note on demo data: {e}")

        print("\n" + "=" * 60)
        print("Database setup completed successfully!")
        print("Start the web application with:")
        print("    python app.py")
        print("=" * 60)

if __name__ == '__main__':
    init_database()
