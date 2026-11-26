from datetime import date, datetime, timedelta
from decimal import Decimal
from models import db, User, Category, Expense, Income, Budget
from database.db_helper import seed_default_categories

def seed_demo_user_and_data(app):
    """
    Populates rich, realistic demo data for testing and project presentation.
    """
    with app.app_context():
        # First ensure default categories exist
        seed_default_categories()

        # Check if demo user already exists
        demo_user = User.query.filter_by(username='alex_cs').first()
        if not demo_user:
            demo_user = User(
                username='alex_cs',
                email='alex@student.edu',
                full_name='Alex Rivera (B.Tech CS)',
                currency='$',
                monthly_budget_limit=Decimal('3500.00'),
                theme_preference='light'
            )
            demo_user.set_password('Demo@123')
            db.session.add(demo_user)
            db.session.commit()
            print("[Info] Demo user created: alex_cs / Demo@123")
        else:
            print("[Info] Demo user alex_cs already exists.")

        # Clean existing demo transactions if any for a fresh demo set
        Expense.query.filter_by(user_id=demo_user.id).delete()
        Income.query.filter_by(user_id=demo_user.id).delete()
        Budget.query.filter_by(user_id=demo_user.id).delete()
        db.session.commit()

        # Map categories by name
        categories = {c.name: c for c in Category.query.all()}

        today = date.today()
        current_year = today.year
        current_month = today.month

        # 1. Seed Budgets for current month
        # Overall Budget
        overall_b = Budget(
            user_id=demo_user.id,
            category_id=None,
            month=current_month,
            year=current_year,
            amount=Decimal('3500.00')
        )
        db.session.add(overall_b)

        # Category budgets
        cat_budgets = [
            ('Food & Dining', Decimal('650.00')),
            ('Transportation', Decimal('300.00')),
            ('Shopping', Decimal('400.00')),
            ('Entertainment', Decimal('250.00')),
            ('Bills & Utilities', Decimal('500.00')),
            ('Education', Decimal('350.00')),
        ]

        for cat_name, b_amt in cat_budgets:
            if cat_name in categories:
                b = Budget(
                    user_id=demo_user.id,
                    category_id=categories[cat_name].id,
                    month=current_month,
                    year=current_year,
                    amount=b_amt
                )
                db.session.add(b)

        # 2. Seed Incomes (Current month and past 2 months)
        income_seeds = [
            # Current Month
            ("Monthly Software Dev Salary", Decimal('4200.00'), date(current_year, current_month, 1), "Salary", "Direct Deposit", "Full-time tech internship salary"),
            ("Freelance UI Design Work", Decimal('850.00'), date(current_year, current_month, 10), "Freelance", "UPI / Online", "Frontend dashboard design client"),
            ("Stock Dividend Payout", Decimal('180.00'), date(current_year, current_month, 15), "Investment", "Bank Transfer", "Quarterly index fund dividend"),
        ]

        # Add past months income for analytics comparison
        for i in range(1, 4):
            past_date = today - timedelta(days=30 * i)
            income_seeds.append((
                f"Monthly Tech Salary ({past_date.strftime('%B')})",
                Decimal('4200.00'),
                past_date.replace(day=1),
                "Salary",
                "Direct Deposit",
                "Monthly software role payout"
            ))
            income_seeds.append((
                f"Freelance Web Project ({past_date.strftime('%B')})",
                Decimal('600.00') + Decimal(i * 50),
                past_date.replace(day=12),
                "Freelance",
                "UPI / Online",
                "Client consulting"
            ))

        for title, amt, dt, cat_name, p_method, desc in income_seeds:
            cat_id = categories.get(cat_name).id if cat_name in categories else None
            inc = Income(
                user_id=demo_user.id,
                category_id=cat_id,
                source_title=title,
                amount=amt,
                date=dt,
                payment_method=p_method,
                description=desc
            )
            db.session.add(inc)

        # 3. Seed Expenses (Current month: realistic distributed transactions)
        expense_seeds = [
            ("Whole Foods Groceries", Decimal('145.50'), date(current_year, current_month, 2), "Food & Dining", "Credit Card", "Weekly pantry staples & vegetables"),
            ("Metro Transit Monthly Pass", Decimal('85.00'), date(current_year, current_month, 3), "Transportation", "Debit Card", "Subway & commuter pass"),
            ("AWS Cloud Hosting & Lab Servers", Decimal('42.80'), date(current_year, current_month, 4), "Education", "Credit Card", "Student project server hosting"),
            ("Internet & Fiber Wi-Fi Bill", Decimal('79.99'), date(current_year, current_month, 5), "Bills & Utilities", "UPI / Online", "High-speed broadband monthly charge"),
            ("Starbucks Team Coffee & Snacks", Decimal('24.50'), date(current_year, current_month, 7), "Food & Dining", "UPI / Online", "SESD sprint planning catchup"),
            ("Algorithm Textbook & Reference", Decimal('65.00'), date(current_year, current_month, 9), "Education", "Debit Card", "System Design interview guide"),
            ("Electricity Utility Bill", Decimal('115.40'), date(current_year, current_month, 10), "Bills & Utilities", "Bank Transfer", "Monthly residential power billing"),
            ("Casual Weekend Dining Out", Decimal('88.20'), date(current_year, current_month, 12), "Food & Dining", "Credit Card", "Dinner with college friends"),
            ("Ergonomic Keyboard & Mouse Pad", Decimal('129.99'), date(current_year, current_month, 14), "Shopping", "Credit Card", "Desk workspace upgrade"),
            ("Cinema Movie Tickets & Popcorn", Decimal('38.00'), date(current_year, current_month, 15), "Entertainment", "UPI / Online", "Weekend movie premiere"),
            ("Spotify & Netflix Subscriptions", Decimal('25.98'), date(current_year, current_month, 16), "Entertainment", "Credit Card", "Monthly digital media renewals"),
            ("Uber Ride to Tech Meetup", Decimal('34.50'), date(current_year, current_month, 17), "Transportation", "UPI / Online", "Downtown hackathon commute"),
            ("Pharmacy Prescription & Vitamins", Decimal('46.75'), date(current_year, current_month, 18), "Healthcare", "Debit Card", "Medical refill & multivitamins"),
            ("Supermarket Provisions", Decimal('162.30'), date(current_year, current_month, 19), "Food & Dining", "Credit Card", "Bi-weekly household supplies"),
            ("Winter Fleece Jacket", Decimal('89.00'), date(current_year, current_month, min(20, today.day)), "Shopping", "Debit Card", "Warm clothing seasonal discount"),
        ]

        # Add past months expenses for analytics trend
        for i in range(1, 4):
            past_date = today - timedelta(days=30 * i)
            past_m = past_date.month
            past_y = past_date.year
            expense_seeds.extend([
                (f"Supermarket Groceries ({past_date.strftime('%b')})", Decimal('520.00'), date(past_y, past_m, 5), "Food & Dining", "Credit Card", "Monthly groceries"),
                (f"Apartment Utilities ({past_date.strftime('%b')})", Decimal('195.00'), date(past_y, past_m, 10), "Bills & Utilities", "Bank Transfer", "Utility charges"),
                (f"Transit & Commute ({past_date.strftime('%b')})", Decimal('120.00'), date(past_y, past_m, 14), "Transportation", "Debit Card", "Fuel & metro"),
                (f"Books & Software ({past_date.strftime('%b')})", Decimal('140.00'), date(past_y, past_m, 18), "Education", "Credit Card", "Academic course subscriptions"),
                (f"Leisure & Outing ({past_date.strftime('%b')})", Decimal('210.00'), date(past_y, past_m, 22), "Entertainment", "UPI / Online", "Dining & activities"),
            ])

        for title, amt, dt, cat_name, p_method, desc in expense_seeds:
            cat_id = categories.get(cat_name).id if cat_name in categories else categories.get('Other Expense').id
            exp = Expense(
                user_id=demo_user.id,
                category_id=cat_id,
                title=title,
                amount=amt,
                date=dt,
                payment_method=p_method,
                description=desc
            )
            db.session.add(exp)

        db.session.commit()
        print("[Success] Demo data successfully populated with realistic transactions!")

if __name__ == '__main__':
    from app import create_app
    app = create_app()
    seed_demo_user_and_data(app)
