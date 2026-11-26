from datetime import date, datetime
from decimal import Decimal
from flask import Blueprint, render_template, request
from sqlalchemy import func, extract
from models import db, Expense, Income, Budget, Category
from utils import login_required, get_current_user

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@dashboard_bp.route('/dashboard')
@login_required
def index():
    user = get_current_user()
    today = date.today()

    # Get selected month and year, defaulting to current
    selected_year = request.args.get('year', type=int) or today.year
    selected_month = request.args.get('month', type=int) or today.month

    # Clamp month bounds
    if selected_month < 1 or selected_month > 12:
        selected_month = today.month

    # 1. Total Monthly Income
    income_query = db.session.query(func.coalesce(func.sum(Income.amount), 0)).filter(
        Income.user_id == user.id,
        extract('year', Income.date) == selected_year,
        extract('month', Income.date) == selected_month
    ).scalar()
    total_income = Decimal(str(income_query))

    # 2. Total Monthly Expenses
    expense_query = db.session.query(func.coalesce(func.sum(Expense.amount), 0)).filter(
        Expense.user_id == user.id,
        extract('year', Expense.date) == selected_year,
        extract('month', Expense.date) == selected_month
    ).scalar()
    total_expenses = Decimal(str(expense_query))

    # 3. Monthly Budget (Overall budget for this month/year, fallback to user's monthly_budget_limit)
    overall_budget_obj = Budget.query.filter_by(
        user_id=user.id,
        category_id=None,
        month=selected_month,
        year=selected_year
    ).first()

    if overall_budget_obj and overall_budget_obj.amount > 0:
        monthly_budget = Decimal(str(overall_budget_obj.amount))
    elif user.monthly_budget_limit and user.monthly_budget_limit > 0:
        monthly_budget = Decimal(str(user.monthly_budget_limit))
    else:
        # Sum of individual category budgets if overall isn't explicitly set
        cat_budgets_sum = db.session.query(func.coalesce(func.sum(Budget.amount), 0)).filter(
            Budget.user_id == user.id,
            Budget.category_id.isnot(None),
            Budget.month == selected_month,
            Budget.year == selected_year
        ).scalar()
        monthly_budget = Decimal(str(cat_budgets_sum))

    # 4. Remaining Budget & Savings Calculations
    remaining_budget = monthly_budget - total_expenses
    current_savings = total_income - total_expenses

    # 5. Budget Usage Percentage
    if monthly_budget > 0:
        budget_usage_pct = round(float((total_expenses / monthly_budget) * 100), 1)
    else:
        budget_usage_pct = 0.0

    # Budget Warning Status
    budget_status = 'normal'
    if monthly_budget > 0:
        if budget_usage_pct >= 100:
            budget_status = 'danger'
        elif budget_usage_pct >= 80:
            budget_status = 'warning'

    # 6. Category-wise Expenses for the Month
    category_expenses = db.session.query(
        Category.name,
        Category.icon,
        Category.color,
        func.sum(Expense.amount).label('total')
    ).join(Expense, Expense.category_id == Category.id).filter(
        Expense.user_id == user.id,
        extract('year', Expense.date) == selected_year,
        extract('month', Expense.date) == selected_month
    ).group_by(Category.id, Category.name, Category.icon, Category.color).order_by(
        func.sum(Expense.amount).desc()
    ).all()

    category_summary = []
    for cat_name, icon, color, total in category_expenses:
        amt = Decimal(str(total))
        pct = round(float((amt / total_expenses) * 100), 1) if total_expenses > 0 else 0
        category_summary.append({
            'name': cat_name,
            'icon': icon,
            'color': color,
            'amount': amt,
            'percentage': pct
        })

    # 7. Category Budgets & Warnings for this month
    cat_budgets = Budget.query.filter(
        Budget.user_id == user.id,
        Budget.category_id.isnot(None),
        Budget.month == selected_month,
        Budget.year == selected_year
    ).all()

    category_budget_alerts = []
    for cb in cat_budgets:
        spent = db.session.query(func.coalesce(func.sum(Expense.amount), 0)).filter(
            Expense.user_id == user.id,
            Expense.category_id == cb.category_id,
            extract('year', Expense.date) == selected_year,
            extract('month', Expense.date) == selected_month
        ).scalar()
        spent_amt = Decimal(str(spent))
        pct = round(float((spent_amt / cb.amount) * 100), 1) if cb.amount > 0 else 0
        if pct >= 80:
            category_budget_alerts.append({
                'category_name': cb.category.name if cb.category else 'Category',
                'budget': cb.amount,
                'spent': spent_amt,
                'percentage': pct,
                'is_exceeded': pct >= 100
            })

    # 8. Recent Combined Transactions (Expenses & Incomes)
    recent_expenses = Expense.query.filter_by(user_id=user.id).order_by(Expense.date.desc(), Expense.id.desc()).limit(5).all()
    recent_incomes = Income.query.filter_by(user_id=user.id).order_by(Income.date.desc(), Income.id.desc()).limit(5).all()

    # Normalize into unified transaction items
    transactions = []
    for exp in recent_expenses:
        transactions.append({
            'type': 'expense',
            'id': exp.id,
            'title': exp.title,
            'amount': exp.amount,
            'date': exp.date,
            'category_name': exp.category.name if exp.category else 'General',
            'category_icon': exp.category.icon if exp.category else 'fa-tags',
            'category_color': exp.category.color if exp.category else '#64748b',
            'payment_method': exp.payment_method
        })
    for inc in recent_incomes:
        transactions.append({
            'type': 'income',
            'id': inc.id,
            'title': inc.source_title,
            'amount': inc.amount,
            'date': inc.date,
            'category_name': inc.category.name if inc.category else 'Income',
            'category_icon': inc.category.icon if inc.category else 'fa-money-bill-wave',
            'category_color': inc.category.color if inc.category else '#10b981',
            'payment_method': inc.payment_method
        })

    # Sort combined transactions by date descending
    transactions.sort(key=lambda t: t['date'], reverse=True)
    recent_transactions = transactions[:7]

    # Generate month-year selection choices (current year and past 2 years)
    current_date_obj = date(selected_year, selected_month, 1)
    month_name = current_date_obj.strftime('%B %Y')

    return render_template(
        'dashboard.html',
        user=user,
        selected_year=selected_year,
        selected_month=selected_month,
        month_name=month_name,
        total_income=total_income,
        total_expenses=total_expenses,
        monthly_budget=monthly_budget,
        remaining_budget=remaining_budget,
        current_savings=current_savings,
        budget_usage_pct=budget_usage_pct,
        budget_status=budget_status,
        category_summary=category_summary,
        category_budget_alerts=category_budget_alerts,
        recent_transactions=recent_transactions
    )
