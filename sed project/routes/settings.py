from datetime import date, timedelta
from decimal import Decimal
from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db, User, Expense, Income, Budget, Category
from utils import login_required, get_current_user

settings_bp = Blueprint('settings', __name__, url_prefix='/settings')

@settings_bp.route('/', methods=['GET', 'POST'])
@login_required
def index():
    user = get_current_user()

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'update_profile':
            full_name = request.form.get('full_name', '').strip()
            email = request.form.get('email', '').strip().lower()
            currency = request.form.get('currency', '$')
            theme_preference = request.form.get('theme_preference', 'light')

            if not full_name:
                flash("Full name cannot be empty.", 'danger')
                return redirect(url_for('settings.index'))

            if not email or '@' not in email:
                flash("A valid email address is required.", 'danger')
                return redirect(url_for('settings.index'))

            # Check if email is used by another user
            existing_email = User.query.filter(User.email == email, User.id != user.id).first()
            if existing_email:
                flash("This email address is already taken by another account.", 'warning')
                return redirect(url_for('settings.index'))

            try:
                user.full_name = full_name
                user.email = email
                user.currency = currency
                user.theme_preference = theme_preference
                db.session.commit()
                flash("Profile details updated successfully!", 'success')
            except Exception as e:
                db.session.rollback()
                flash("Failed to update profile.", 'danger')

        elif action == 'change_password':
            current_password = request.form.get('current_password', '')
            new_password = request.form.get('new_password', '')
            confirm_password = request.form.get('confirm_password', '')

            if not user.check_password(current_password):
                flash("Incorrect current password.", 'danger')
                return redirect(url_for('settings.index'))

            if len(new_password) < 6:
                flash("New password must be at least 6 characters long.", 'warning')
                return redirect(url_for('settings.index'))

            if new_password != confirm_password:
                flash("New passwords do not match.", 'danger')
                return redirect(url_for('settings.index'))

            try:
                user.set_password(new_password)
                db.session.commit()
                flash("Password changed successfully!", 'success')
            except Exception as e:
                db.session.rollback()
                flash("Failed to change password.", 'danger')

        return redirect(url_for('settings.index'))

    currencies = [
        ('$', 'USD ($) - US Dollar'),
        ('₹', 'INR (₹) - Indian Rupee'),
        ('€', 'EUR (€) - Euro'),
        ('£', 'GBP (£) - British Pound'),
        ('¥', 'JPY (¥) - Japanese Yen'),
        ('C$', 'CAD (C$) - Canadian Dollar'),
        ('A$', 'AUD (A$) - Australian Dollar'),
        ('AED', 'AED - UAE Dirham'),
        ('S$', 'SGD (S$) - Singapore Dollar')
    ]

    return render_template('settings.html', user=user, currencies=currencies)

@settings_bp.route('/toggle-theme', methods=['POST'])
@login_required
def toggle_theme():
    user = get_current_user()
    theme = request.form.get('theme', 'light')
    if theme in ['light', 'dark']:
        user.theme_preference = theme
        db.session.commit()
    return redirect(request.referrer or url_for('dashboard.index'))

@settings_bp.route('/seed-demo-data', methods=['POST'])
@login_required
def seed_demo_data():
    """Seeds rich sample data specifically for the currently logged-in user."""
    user = get_current_user()
    categories = {c.name: c for c in Category.query.all()}

    today = date.today()
    current_year = today.year
    current_month = today.month

    try:
        # Clear existing data for fresh demo seed
        Expense.query.filter_by(user_id=user.id).delete()
        Income.query.filter_by(user_id=user.id).delete()
        Budget.query.filter_by(user_id=user.id).delete()
        db.session.commit()

        # Budgets
        user.monthly_budget_limit = Decimal('3500.00')
        overall_b = Budget(
            user_id=user.id,
            category_id=None,
            month=current_month,
            year=current_year,
            amount=Decimal('3500.00')
        )
        db.session.add(overall_b)

        cat_budgets = [
            ('Food & Dining', Decimal('650.00')),
            ('Transportation', Decimal('300.00')),
            ('Shopping', Decimal('400.00')),
            ('Entertainment', Decimal('250.00')),
            ('Bills & Utilities', Decimal('500.00')),
            ('Education', Decimal('350.00')),
        ]
        for cname, b_amt in cat_budgets:
            if cname in categories:
                b = Budget(
                    user_id=user.id,
                    category_id=categories[cname].id,
                    month=current_month,
                    year=current_year,
                    amount=b_amt
                )
                db.session.add(b)

        # Incomes
        income_samples = [
            ("Monthly Software Dev Salary", Decimal('4200.00'), date(current_year, current_month, 1), "Salary", "Direct Deposit", "Full-time software internship"),
            ("Freelance UI/UX Client Project", Decimal('850.00'), date(current_year, current_month, 8), "Freelance", "UPI / Online", "Dashboard wireframe design"),
            ("Quarterly Mutual Fund Dividend", Decimal('190.00'), date(current_year, current_month, 15), "Investment", "Bank Transfer", "Index fund dividend"),
        ]

        # Past months income for chart trend
        for i in range(1, 4):
            past_date = today - timedelta(days=30 * i)
            income_samples.append((
                f"Monthly Salary ({past_date.strftime('%B')})",
                Decimal('4200.00'),
                past_date.replace(day=1),
                "Salary",
                "Direct Deposit",
                "Monthly software role payout"
            ))
            income_samples.append((
                f"Freelance Client Work ({past_date.strftime('%B')})",
                Decimal('550.00') + Decimal(i * 75),
                past_date.replace(day=12),
                "Freelance",
                "UPI / Online",
                "Client consulting"
            ))

        for title, amt, dt, cname, pm, desc in income_samples:
            cid = categories.get(cname).id if cname in categories else None
            db.session.add(Income(
                user_id=user.id,
                category_id=cid,
                source_title=title,
                amount=amt,
                date=dt,
                payment_method=pm,
                description=desc
            ))

        # Expenses
        expense_samples = [
            ("Organic Groceries & Produce", Decimal('145.50'), date(current_year, current_month, 2), "Food & Dining", "Credit Card", "Supermarket run"),
            ("Metro Subway Monthly Pass", Decimal('85.00'), date(current_year, current_month, 3), "Transportation", "Debit Card", "Transit commuter card"),
            ("AWS Cloud & Docker Server", Decimal('42.80'), date(current_year, current_month, 4), "Education", "Credit Card", "SESD academic project hosting"),
            ("Fiber Internet Broadband", Decimal('79.99'), date(current_year, current_month, 5), "Bills & Utilities", "UPI / Online", "Home Wi-Fi 300 Mbps"),
            ("Coffee & Bakery with Study Group", Decimal('24.50'), date(current_year, current_month, 7), "Food & Dining", "UPI / Online", "Library study session"),
            ("Software Architecture Textbook", Decimal('65.00'), date(current_year, current_month, 9), "Education", "Debit Card", "Clean Architecture & Design"),
            ("Electricity & Water Utility Bill", Decimal('115.40'), date(current_year, current_month, 10), "Bills & Utilities", "Bank Transfer", "Monthly apartment utilities"),
            ("Weekend Bistro Dinner", Decimal('88.20'), date(current_year, current_month, 12), "Food & Dining", "Credit Card", "Dinner with friends"),
            ("Wireless Mechanical Keyboard", Decimal('129.99'), date(current_year, current_month, 14), "Shopping", "Credit Card", "Coding setup upgrade"),
            ("Cinema Tickets & Snacks", Decimal('38.00'), date(current_year, current_month, 15), "Entertainment", "UPI / Online", "Weekend movie night"),
            ("Spotify & Streaming Subscriptions", Decimal('25.98'), date(current_year, current_month, 16), "Entertainment", "Credit Card", "Digital streaming licenses"),
            ("Uber Ride to Airport", Decimal('34.50'), date(current_year, current_month, 17), "Transportation", "UPI / Online", "Commute to conference"),
            ("Prescription & Vitamins", Decimal('46.75'), date(current_year, current_month, 18), "Healthcare", "Debit Card", "Health care & vitamins"),
            ("Gourmet Dinner & Takeout", Decimal('62.50'), date(current_year, current_month, 19), "Food & Dining", "Credit Card", "Thai takeout"),
            ("Winter Puffer Jacket", Decimal('89.00'), date(current_year, current_month, min(20, today.day)), "Shopping", "Debit Card", "Warm clothes"),
        ]

        for i in range(1, 4):
            past_date = today - timedelta(days=30 * i)
            pm = past_date.month
            py = past_date.year
            expense_samples.extend([
                (f"Supermarket Groceries ({past_date.strftime('%b')})", Decimal('510.00'), date(py, pm, 5), "Food & Dining", "Credit Card", "Monthly groceries"),
                (f"Apartment Utilities ({past_date.strftime('%b')})", Decimal('190.00'), date(py, pm, 10), "Bills & Utilities", "Bank Transfer", "Utility charges"),
                (f"Transit & Commute ({past_date.strftime('%b')})", Decimal('110.00'), date(py, pm, 14), "Transportation", "Debit Card", "Fuel & subway"),
                (f"Online Courses & Lab ({past_date.strftime('%b')})", Decimal('135.00'), date(py, pm, 18), "Education", "Credit Card", "Certifications"),
                (f"Leisure & Events ({past_date.strftime('%b')})", Decimal('195.00'), date(py, pm, 22), "Entertainment", "UPI / Online", "Dining & leisure"),
            ])

        for title, amt, dt, cname, pm, desc in expense_samples:
            cid = categories.get(cname).id if cname in categories else categories.get('Other Expense').id
            db.session.add(Expense(
                user_id=user.id,
                category_id=cid,
                title=title,
                amount=amt,
                date=dt,
                payment_method=pm,
                description=desc
            ))

        db.session.commit()
        flash("Sample demo data successfully populated! Check your Dashboard and Analytics.", 'success')
    except Exception as e:
        db.session.rollback()
        flash(f"Error seeding demo data: {str(e)}", 'danger')

    return redirect(url_for('dashboard.index'))

@settings_bp.route('/reset-data', methods=['POST'])
@login_required
def reset_data():
    """Clears all financial transactions and budgets for current user."""
    user = get_current_user()
    try:
        Expense.query.filter_by(user_id=user.id).delete()
        Income.query.filter_by(user_id=user.id).delete()
        Budget.query.filter_by(user_id=user.id).delete()
        db.session.commit()
        flash("All your transactions and budget targets have been reset.", 'info')
    except Exception as e:
        db.session.rollback()
        flash("Failed to reset data.", 'danger')

    return redirect(url_for('settings.index'))
