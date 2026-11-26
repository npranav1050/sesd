from datetime import datetime, date
from decimal import Decimal
from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy import or_
from models import db, Expense, Category
from utils import login_required, get_current_user

expenses_bp = Blueprint('expenses', __name__, url_prefix='/expenses')

def get_user_expense_categories(user_id):
    """Retrieve all available expense categories for user (default + custom)."""
    return Category.query.filter(
        Category.type == 'expense',
        or_(Category.user_id == user_id, Category.is_default == True)
    ).order_by(Category.name.asc()).all()

@expenses_bp.route('/')
@login_required
def index():
    user = get_current_user()
    
    # Query parameters
    page = request.args.get('page', 1, type=int)
    per_page = 10
    search = request.args.get('search', '').strip()
    category_id = request.args.get('category_id', type=int)
    start_date = request.args.get('start_date', '').strip()
    end_date = request.args.get('end_date', '').strip()
    payment_method = request.args.get('payment_method', '').strip()

    # Base query restricted to current user
    query = Expense.query.filter_by(user_id=user.id)

    # Search filter
    if search:
        query = query.filter(
            or_(
                Expense.title.ilike(f'%{search}%'),
                Expense.description.ilike(f'%{search}%')
            )
        )

    # Category filter
    if category_id:
        query = query.filter(Expense.category_id == category_id)

    # Date filters
    if start_date:
        try:
            s_date = datetime.strptime(start_date, '%Y-%m-%d').date()
            query = query.filter(Expense.date >= s_date)
        except ValueError:
            pass

    if end_date:
        try:
            e_date = datetime.strptime(end_date, '%Y-%m-%d').date()
            query = query.filter(Expense.date <= e_date)
        except ValueError:
            pass

    # Payment method filter
    if payment_method:
        query = query.filter(Expense.payment_method == payment_method)

    # Total amount for filtered results
    total_filtered_amount = sum((exp.amount for exp in query.all()), Decimal('0.00'))

    # Paginate (order by date descending, then id descending)
    pagination = query.order_by(Expense.date.desc(), Expense.id.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    expenses = pagination.items

    categories = get_user_expense_categories(user.id)
    payment_methods = ['Cash', 'Credit Card', 'Debit Card', 'UPI / Online', 'Bank Transfer', 'Cheque']

    return render_template(
        'expenses.html',
        expenses=expenses,
        pagination=pagination,
        categories=categories,
        payment_methods=payment_methods,
        search=search,
        selected_category=category_id,
        start_date=start_date,
        end_date=end_date,
        payment_method=payment_method,
        total_filtered_amount=total_filtered_amount
    )

@expenses_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    user = get_current_user()
    categories = get_user_expense_categories(user.id)
    payment_methods = ['Cash', 'Credit Card', 'Debit Card', 'UPI / Online', 'Bank Transfer', 'Cheque']

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        amount_str = request.form.get('amount', '').strip()
        category_id = request.form.get('category_id', type=int)
        expense_date_str = request.form.get('date', '').strip()
        payment_method = request.form.get('payment_method', 'Cash')
        description = request.form.get('description', '').strip()

        # Validations
        errors = []
        if not title:
            errors.append("Expense Title is required.")
        
        try:
            amount = Decimal(amount_str)
            if amount <= 0:
                errors.append("Amount must be greater than zero.")
        except Exception:
            errors.append("Please enter a valid monetary amount.")

        if not category_id:
            errors.append("Please select a category.")

        try:
            expense_date = datetime.strptime(expense_date_str, '%Y-%m-%d').date()
        except Exception:
            errors.append("Please enter a valid date (YYYY-MM-DD).")

        if errors:
            for err in errors:
                flash(err, 'danger')
            return render_template(
                'add_expense.html',
                categories=categories,
                payment_methods=payment_methods,
                title=title,
                amount=amount_str,
                category_id=category_id,
                date=expense_date_str,
                payment_method=payment_method,
                description=description
            )

        # Create expense
        try:
            new_expense = Expense(
                user_id=user.id,
                category_id=category_id,
                title=title,
                amount=amount,
                date=expense_date,
                payment_method=payment_method,
                description=description
            )
            db.session.add(new_expense)
            db.session.commit()

            flash(f"Expense '{title}' for {user.currency}{amount:.2f} recorded successfully!", 'success')
            return redirect(url_for('expenses.index'))
        except Exception as e:
            db.session.rollback()
            flash("Failed to save expense. Please try again.", 'danger')

    today_str = date.today().strftime('%Y-%m-%d')
    return render_template(
        'add_expense.html',
        categories=categories,
        payment_methods=payment_methods,
        date=today_str
    )

@expenses_bp.route('/edit/<int:expense_id>', methods=['GET', 'POST'])
@login_required
def edit(expense_id):
    user = get_current_user()
    expense = Expense.query.filter_by(id=expense_id, user_id=user.id).first_or_404()
    categories = get_user_expense_categories(user.id)
    payment_methods = ['Cash', 'Credit Card', 'Debit Card', 'UPI / Online', 'Bank Transfer', 'Cheque']

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        amount_str = request.form.get('amount', '').strip()
        category_id = request.form.get('category_id', type=int)
        expense_date_str = request.form.get('date', '').strip()
        payment_method = request.form.get('payment_method', 'Cash')
        description = request.form.get('description', '').strip()

        errors = []
        if not title:
            errors.append("Expense Title is required.")
        
        try:
            amount = Decimal(amount_str)
            if amount <= 0:
                errors.append("Amount must be greater than zero.")
        except Exception:
            errors.append("Please enter a valid monetary amount.")

        if not category_id:
            errors.append("Please select a category.")

        try:
            expense_date = datetime.strptime(expense_date_str, '%Y-%m-%d').date()
        except Exception:
            errors.append("Please enter a valid date (YYYY-MM-DD).")

        if errors:
            for err in errors:
                flash(err, 'danger')
            return render_template(
                'edit_expense.html',
                expense=expense,
                categories=categories,
                payment_methods=payment_methods
            )

        try:
            expense.title = title
            expense.amount = amount
            expense.category_id = category_id
            expense.date = expense_date
            expense.payment_method = payment_method
            expense.description = description
            db.session.commit()

            flash(f"Expense '{title}' updated successfully!", 'success')
            return redirect(url_for('expenses.index'))
        except Exception as e:
            db.session.rollback()
            flash("Error updating expense. Please try again.", 'danger')

    return render_template(
        'edit_expense.html',
        expense=expense,
        categories=categories,
        payment_methods=payment_methods
    )

@expenses_bp.route('/delete/<int:expense_id>', methods=['POST'])
@login_required
def delete(expense_id):
    user = get_current_user()
    expense = Expense.query.filter_by(id=expense_id, user_id=user.id).first_or_404()
    title = expense.title
    try:
        db.session.delete(expense)
        db.session.commit()
        flash(f"Expense '{title}' has been deleted.", 'info')
    except Exception as e:
        db.session.rollback()
        flash("Failed to delete expense.", 'danger')

    return redirect(request.referrer or url_for('expenses.index'))
