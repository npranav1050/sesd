import csv
import io
from datetime import datetime, date, timedelta
from decimal import Decimal
from flask import Blueprint, render_template, request, Response
from sqlalchemy import func, extract
from models import db, Expense, Income, Category
from utils import login_required, get_current_user

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')

@reports_bp.route('/')
@login_required
def index():
    user = get_current_user()
    today = date.today()

    # Report type: 'monthly', 'weekly', 'daily', 'custom'
    report_type = request.args.get('report_type', 'monthly')
    start_date_str = request.args.get('start_date', '')
    end_date_str = request.args.get('end_date', '')

    if report_type == 'daily':
        start_date = today
        end_date = today
    elif report_type == 'weekly':
        # Current week (Monday to Sunday)
        start_date = today - timedelta(days=today.weekday())
        end_date = start_date + timedelta(days=6)
    elif report_type == 'custom' and start_date_str and end_date_str:
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        except ValueError:
            start_date = date(today.year, today.month, 1)
            end_date = today
    else:
        # Default: current month
        report_type = 'monthly'
        start_date = date(today.year, today.month, 1)
        # End of current month
        next_month = today.month + 1 if today.month < 12 else 1
        next_year = today.year if today.month < 12 else today.year + 1
        end_date = date(next_year, next_month, 1) - timedelta(days=1)

    # 1. Total Income in date range
    total_income_query = db.session.query(func.coalesce(func.sum(Income.amount), 0)).filter(
        Income.user_id == user.id,
        Income.date >= start_date,
        Income.date <= end_date
    ).scalar()
    total_income = Decimal(str(total_income_query))

    # 2. Total Expenses in date range
    total_expense_query = db.session.query(func.coalesce(func.sum(Expense.amount), 0)).filter(
        Expense.user_id == user.id,
        Expense.date >= start_date,
        Expense.date <= end_date
    ).scalar()
    total_expenses = Decimal(str(total_expense_query))

    net_balance = total_income - total_expenses
    savings_rate = round(float((net_balance / total_income) * 100), 1) if total_income > 0 else 0

    # 3. Category-wise Expense Breakdown
    category_breakdown = db.session.query(
        Category.name,
        Category.icon,
        Category.color,
        func.count(Expense.id).label('tx_count'),
        func.sum(Expense.amount).label('total')
    ).join(Expense, Expense.category_id == Category.id).filter(
        Expense.user_id == user.id,
        Expense.date >= start_date,
        Expense.date <= end_date
    ).group_by(Category.id, Category.name, Category.icon, Category.color).order_by(
        func.sum(Expense.amount).desc()
    ).all()

    category_reports = []
    for name, icon, color, count, total in category_breakdown:
        amt = Decimal(str(total))
        pct = round(float((amt / total_expenses) * 100), 1) if total_expenses > 0 else 0
        category_reports.append({
            'name': name,
            'icon': icon,
            'color': color,
            'count': count,
            'total': amt,
            'percentage': pct
        })

    # 4. Payment Method Breakdown
    payment_breakdown = db.session.query(
        Expense.payment_method,
        func.count(Expense.id).label('count'),
        func.sum(Expense.amount).label('total')
    ).filter(
        Expense.user_id == user.id,
        Expense.date >= start_date,
        Expense.date <= end_date
    ).group_by(Expense.payment_method).order_by(
        func.sum(Expense.amount).desc()
    ).all()

    # 5. List of transactions in the range
    expenses = Expense.query.filter(
        Expense.user_id == user.id,
        Expense.date >= start_date,
        Expense.date <= end_date
    ).order_by(Expense.date.desc(), Expense.id.desc()).all()

    # Calculate average daily spend
    days_count = max(1, (end_date - start_date).days + 1)
    daily_avg_spend = total_expenses / Decimal(str(days_count))

    # Highest single expense
    highest_expense = max([e.amount for e in expenses], default=Decimal('0.00'))

    return render_template(
        'reports.html',
        report_type=report_type,
        start_date=start_date.strftime('%Y-%m-%d'),
        end_date=end_date.strftime('%Y-%m-%d'),
        total_income=total_income,
        total_expenses=total_expenses,
        net_balance=net_balance,
        savings_rate=savings_rate,
        days_count=days_count,
        daily_avg_spend=daily_avg_spend,
        highest_expense=highest_expense,
        category_reports=category_reports,
        payment_breakdown=payment_breakdown,
        expenses=expenses
    )

@reports_bp.route('/export/csv')
@login_required
def export_csv():
    user = get_current_user()
    today = date.today()

    start_date_str = request.args.get('start_date', '')
    end_date_str = request.args.get('end_date', '')
    export_type = request.args.get('type', 'all')  # 'expenses', 'income', or 'all'

    try:
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date() if start_date_str else date(2000, 1, 1)
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date() if end_date_str else date(2099, 12, 31)
    except ValueError:
        start_date = date(2000, 1, 1)
        end_date = date(2099, 12, 31)

    output = io.StringIO()
    writer = csv.writer(output)

    # Write CSV Header
    writer.writerow([
        "Transaction Type",
        "Date",
        "Title / Source",
        "Category",
        "Payment Method",
        f"Amount ({user.currency})",
        "Description"
    ])

    rows = []

    if export_type in ['expenses', 'all']:
        expenses = Expense.query.filter(
            Expense.user_id == user.id,
            Expense.date >= start_date,
            Expense.date <= end_date
        ).order_by(Expense.date.asc()).all()
        for e in expenses:
            rows.append([
                "Expense",
                e.date.strftime('%Y-%m-%d'),
                e.title,
                e.category.name if e.category else 'General',
                e.payment_method,
                f"{e.amount:.2f}",
                e.description or ''
            ])

    if export_type in ['income', 'all']:
        incomes = Income.query.filter(
            Income.user_id == user.id,
            Income.date >= start_date,
            Income.date <= end_date
        ).order_by(Income.date.asc()).all()
        for i in incomes:
            rows.append([
                "Income",
                i.date.strftime('%Y-%m-%d'),
                i.source_title,
                i.category.name if i.category else 'Income',
                i.payment_method,
                f"{i.amount:.2f}",
                i.description or ''
            ])

    # Sort combined rows by Date
    rows.sort(key=lambda r: r[1])
    for row in rows:
        writer.writerow(row)

    output.seek(0)
    filename = f"financial_report_{user.username}_{today.strftime('%Y%m%d')}.csv"

    # Add UTF-8 BOM so Excel opens with proper encoding
    csv_bytes = ('\ufeff' + output.getvalue()).encode('utf-8')

    return Response(
        csv_bytes,
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
