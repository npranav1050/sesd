import pymysql
from flask import current_app
from models import db, Category

DEFAULT_EXPENSE_CATEGORIES = [
    {'name': 'Food & Dining', 'type': 'expense', 'icon': 'fa-utensils', 'color': '#f97316'},
    {'name': 'Transportation', 'type': 'expense', 'icon': 'fa-car', 'color': '#3b82f6'},
    {'name': 'Education', 'type': 'expense', 'icon': 'fa-graduation-cap', 'color': '#8b5cf6'},
    {'name': 'Shopping', 'type': 'expense', 'icon': 'fa-bag-shopping', 'color': '#ec4899'},
    {'name': 'Entertainment', 'type': 'expense', 'icon': 'fa-film', 'color': '#eab308'},
    {'name': 'Healthcare', 'type': 'expense', 'icon': 'fa-heart-pulse', 'color': '#ef4444'},
    {'name': 'Bills & Utilities', 'type': 'expense', 'icon': 'fa-file-invoice-dollar', 'color': '#06b6d4'},
    {'name': 'Travel', 'type': 'expense', 'icon': 'fa-plane-departure', 'color': '#14b8a6'},
    {'name': 'Other Expense', 'type': 'expense', 'icon': 'fa-ellipsis', 'color': '#64748b'}
]

DEFAULT_INCOME_CATEGORIES = [
    {'name': 'Salary', 'type': 'income', 'icon': 'fa-money-bill-wave', 'color': '#10b981'},
    {'name': 'Freelance', 'type': 'income', 'icon': 'fa-laptop-code', 'color': '#6366f1'},
    {'name': 'Investment', 'type': 'income', 'icon': 'fa-chart-line', 'color': '#059669'},
    {'name': 'Business', 'type': 'income', 'icon': 'fa-briefcase', 'color': '#0284c7'},
    {'name': 'Allowance & Gifts', 'type': 'income', 'icon': 'fa-gift', 'color': '#d946ef'},
    {'name': 'Other Income', 'type': 'income', 'icon': 'fa-circle-dollar-to-slot', 'color': '#64748b'}
]

def ensure_database_exists(config):
    """
    Connects to MySQL server (without specifying DB name) to create
    the target database if it doesn't already exist.
    """
    uri = config.get('SQLALCHEMY_DATABASE_URI', '')
    if uri.startswith('sqlite'):
        return True, "Using SQLite database."

    host = config.get('DB_HOST', 'localhost')
    port = int(config.get('DB_PORT', 3306))
    user = config.get('DB_USER', 'root')
    password = config.get('DB_PASSWORD', '')
    db_name = config.get('DB_NAME', 'personal_expense_tracker')

    try:
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            charset='utf8mb4',
            connect_timeout=2
        )
        with conn.cursor() as cursor:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        conn.commit()
        conn.close()
        return True, f"Database `{db_name}` is ready."
    except Exception as e:
        return False, str(e)

def seed_default_categories():
    """
    Seeds standard default categories if none exist in the database.
    """
    try:
        # Check if default categories already exist
        existing = Category.query.filter_by(is_default=True).first()
        if existing:
            return

        all_defaults = DEFAULT_EXPENSE_CATEGORIES + DEFAULT_INCOME_CATEGORIES
        for cat_data in all_defaults:
            cat = Category(
                user_id=None,
                name=cat_data['name'],
                type=cat_data['type'],
                icon=cat_data['icon'],
                color=cat_data['color'],
                is_default=True
            )
            db.session.add(cat)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"[Warning] Failed to seed default categories: {e}")
