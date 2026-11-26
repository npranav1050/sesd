from datetime import date
from decimal import Decimal
from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy import func, extract, or_
from models import db, Budget, Expense, Category
from utils import login_required, get_current_user

budgets_bp = Blueprint('budgets', __name__, url_prefix='/budgets')

@budgets_bp.route('/')
@login_required
def index():
    user = get_current_user()
    today = date.today()

    selected_year = request.args.get('year', type=int) or today.year
    selected_month = request.args.get('month', type=int) or today.month

    # 1. Overall Monthly Budget
    overall_budget_obj = Budget.query.filter_by(
        user_id=user.id,
        category_id=None,
        month=selected_month,
        year=selected_year
    ).first()

    # Total expenses across all categories for this month
    overall_spent_query = db.session.query(func.coalesce(func.sum(Expense.amount), 0)).filter(
        Expense.user_id == user.id,
        extract('year', Expense.date) == selected_year,
        extract('month', Expense.date) == selected_month
    ).scalar()
    overall_spent = Decimal(str(overall_spent_query))

    overall_budget_amount = overall_budget_obj.amount if overall_budget_obj else Decimal('0.00')
    overall_pct = round(float((overall_spent / overall_budget_amount) * 100), 1) if overall_budget_amount > 0 else 0
    overall_remaining = overall_budget_amount - overall_spent

    overall_status = 'normal'
    if overall_budget_amount > 0:
        if overall_pct >= 100:
            overall_status = 'danger'
        elif overall_pct >= 80:
            overall_status = 'warning'

    # 2. Category Budgets for this month
    category_budgets = Budget.query.filter(
        Budget.user_id == user.id,
        Budget.category_id.isnot(None),
        Budget.month == selected_month,
        Budget.year == selected_year
    ).all()

    category_budget_details = []
    budgeted_category_ids = set()

    for b in category_budgets:
        budgeted_category_ids.add(b.category_id)
        # Calculate spent for this category in this month
        cat_spent_query = db.session.query(func.coalesce(func.sum(Expense.amount), 0)).filter(
            Expense.user_id == user.id,
            Expense.category_id == b.category_id,
            extract('year', Expense.date) == selected_year,
            extract('month', Expense.date) == selected_month
        ).scalar()
        cat_spent = Decimal(str(cat_spent_query))
        pct = round(float((cat_spent / b.amount) * 100), 1) if b.amount > 0 else 0
        rem = b.amount - cat_spent

        status = 'normal'
        if pct >= 100:
            status = 'danger'
        elif pct >= 80:
            status = 'warning'

        category_budget_details.append({
            'budget_id': b.id,
            'category': b.category,
            'amount': b.amount,
            'spent': cat_spent,
            'remaining': rem,
            'percentage': pct,
            'status': status
        })

    # Get available expense categories that don't have a budget yet for this month
    all_categories = Category.query.filter(
        Category.type == 'expense',
        or_(Category.user_id == user.id, Category.is_default == True)
    ).order_by(Category.name.asc()).all()

    month_name = date(selected_year, selected_month, 1).strftime('%B %Y')

    return render_template(
        'budgets.html',
        selected_year=selected_year,
        selected_month=selected_month,
        month_name=month_name,
        overall_budget=overall_budget_amount,
        overall_budget_obj=overall_budget_obj,
        overall_spent=overall_spent,
        overall_remaining=overall_remaining,
        overall_pct=overall_pct,
        overall_status=overall_status,
        category_budget_details=category_budget_details,
        categories=all_categories
    )

@budgets_bp.route('/set', methods=['POST'])
@login_required
def set_budget():
    user = get_current_user()
    budget_type = request.form.get('budget_type')  # 'overall' or 'category'
    month = request.form.get('month', type=int)
    year = request.form.get('year', type=int)
    amount_str = request.form.get('amount', '').strip()
    category_id = request.form.get('category_id', type=int) if budget_type == 'category' else None

    if not month or not year or not amount_str:
        flash("Month, year, and budget amount are required.", 'danger')
        return redirect(url_for('budgets.index', month=month, year=year))

    try:
        amount = Decimal(amount_str)
        if amount <= 0:
            flash("Budget amount must be greater than zero.", 'danger')
            return redirect(url_for('budgets.index', month=month, year=year))
    except Exception:
        flash("Invalid monetary amount.", 'danger')
        return redirect(url_for('budgets.index', month=month, year=year))

    # Check if budget already exists for this slot
    budget = Budget.query.filter_by(
        user_id=user.id,
        category_id=category_id,
        month=month,
        year=year
    ).first()

    try:
        if budget:
            budget.amount = amount
            flash(f"Budget updated to {user.currency}{amount:.2f}.", 'success')
        else:
            budget = Budget(
                user_id=user.id,
                category_id=category_id,
                month=month,
                year=year,
                amount=amount
            )
            db.session.add(budget)
            flash(f"Budget set for {user.currency}{amount:.2f}.", 'success')

        # Also update user's general monthly_budget_limit if overall
        if budget_type == 'overall':
            user.monthly_budget_limit = amount

        db.session.commit()
    except Exception as e:
        db.session.rollback()
        flash("Failed to save budget.", 'danger')

    return redirect(url_for('budgets.index', month=month, year=year))

@budgets_bp.route('/delete/<int:budget_id>', methods=['POST'])
@login_required
def delete(budget_id):
    user = get_current_user()
    budget = Budget.query.filter_by(id=budget_id, user_id=user.id).first_or_404()
    month = budget.month
    year = budget.year
    try:
        db.session.delete(budget)
        db.session.commit()
        flash("Budget target deleted successfully.", 'info')
    except Exception as e:
        db.session.rollback()
        flash("Failed to delete budget.", 'danger')

    return redirect(url_for('budgets.index', month=month, year=year))
