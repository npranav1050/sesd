from datetime import date, datetime, timedelta
from decimal import Decimal
from flask import Blueprint, render_template, request, jsonify
from sqlalchemy import func, extract
from models import db, Expense, Income, Budget, Category
from utils import login_required, get_current_user

analytics_bp = Blueprint('analytics', __name__, url_prefix='/analytics')

@analytics_bp.route('/')
@login_required
def index():
    today = date.today()
    selected_year = request.args.get('year', type=int) or today.year
    selected_month = request.args.get('month', type=int) or today.month

    month_name = date(selected_year, selected_month, 1).strftime('%B %Y')
    return render_template(
        'analytics.html',
        selected_year=selected_year,
        selected_month=selected_month,
        month_name=month_name
    )

@analytics_bp.route('/api/monthly-trend')
@login_required
def api_monthly_trend():
    """
    Returns daily expense distribution for the selected month/year.
    """
    user = get_current_user()
    today = date.today()
    year = request.args.get('year', type=int) or today.year
    month = request.args.get('month', type=int) or today.month

    # Number of days in this month
    if month in [1, 3, 5, 7, 8, 10, 12]:
        days_in_month = 31
    elif month in [4, 6, 9, 11]:
        days_in_month = 30
    else:
        is_leap = (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0))
        days_in_month = 29 if is_leap else 28

    # Query daily sums
    results = db.session.query(
        extract('day', Expense.date).label('day'),
        func.sum(Expense.amount).label('total')
    ).filter(
        Expense.user_id == user.id,
        extract('year', Expense.date) == year,
        extract('month', Expense.date) == month
    ).group_by(extract('day', Expense.date)).all()

    daily_map = {int(r.day): float(r.total) for r in results}

    labels = [f"{day}" for day in range(1, days_in_month + 1)]
    data = [daily_map.get(day, 0.0) for day in range(1, days_in_month + 1)]

    return jsonify({
        'labels': labels,
        'data': data,
        'month_name': date(year, month, 1).strftime('%B %Y')
    })

@analytics_bp.route('/api/category-spending')
@login_required
def api_category_spending():
    """
    Returns category-wise expense breakdown for doughnut chart.
    """
    user = get_current_user()
    today = date.today()
    year = request.args.get('year', type=int) or today.year
    month = request.args.get('month', type=int) or today.month

    results = db.session.query(
        Category.name,
        Category.color,
        func.sum(Expense.amount).label('total')
    ).join(Expense, Expense.category_id == Category.id).filter(
        Expense.user_id == user.id,
        extract('year', Expense.date) == year,
        extract('month', Expense.date) == month
    ).group_by(Category.id, Category.name, Category.color).order_by(
        func.sum(Expense.amount).desc()
    ).all()

    labels = [r.name for r in results]
    data = [float(r.total) for r in results]
    colors = [r.color or '#4f46e5' for r in results]

    return jsonify({
        'labels': labels,
        'data': data,
        'colors': colors,
        'total': sum(data)
    })

@analytics_bp.route('/api/income-vs-expense')
@login_required
def api_income_vs_expense():
    """
    Returns Income vs Expense grouped comparison for the last 6 months.
    """
    user = get_current_user()
    today = date.today()

    labels = []
    income_data = []
    expense_data = []

    # Iterate backwards 6 months up to current
    for i in range(5, -1, -1):
        # Calculate month and year
        m = today.month - i
        y = today.year
        while m <= 0:
            m += 12
            y -= 1

        month_label = date(y, m, 1).strftime('%b %Y')
        labels.append(month_label)

        # Total Income for month
        inc_val = db.session.query(func.coalesce(func.sum(Income.amount), 0)).filter(
            Income.user_id == user.id,
            extract('year', Income.date) == y,
            extract('month', Income.date) == m
        ).scalar()
        income_data.append(float(inc_val))

        # Total Expense for month
        exp_val = db.session.query(func.coalesce(func.sum(Expense.amount), 0)).filter(
            Expense.user_id == user.id,
            extract('year', Expense.date) == y,
            extract('month', Expense.date) == m
        ).scalar()
        expense_data.append(float(exp_val))

    return jsonify({
        'labels': labels,
        'income': income_data,
        'expense': expense_data
    })

@analytics_bp.route('/api/budget-vs-actual')
@login_required
def api_budget_vs_actual():
    """
    Returns Budget vs Actual spending per category for the selected month/year.
    """
    user = get_current_user()
    today = date.today()
    year = request.args.get('year', type=int) or today.year
    month = request.args.get('month', type=int) or today.month

    # Get all category budgets for this month
    budgets = Budget.query.filter(
        Budget.user_id == user.id,
        Budget.category_id.isnot(None),
        Budget.month == month,
        Budget.year == year
    ).all()

    labels = []
    budget_amounts = []
    actual_amounts = []

    for b in budgets:
        labels.append(b.category.name if b.category else 'Category')
        budget_amounts.append(float(b.amount))

        actual_spent = db.session.query(func.coalesce(func.sum(Expense.amount), 0)).filter(
            Expense.user_id == user.id,
            Expense.category_id == b.category_id,
            extract('year', Expense.date) == year,
            extract('month', Expense.date) == month
        ).scalar()
        actual_amounts.append(float(actual_spent))

    return jsonify({
        'labels': labels,
        'budget': budget_amounts,
        'actual': actual_amounts
    })
