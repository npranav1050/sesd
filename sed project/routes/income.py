from datetime import datetime, date
from decimal import Decimal
from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy import or_
from models import db, Income, Category
from utils import login_required, get_current_user

income_bp = Blueprint('income', __name__, url_prefix='/income')

def get_user_income_categories(user_id):
    """Retrieve all available income categories for user (default + custom)."""
    return Category.query.filter(
        Category.type == 'income',
        or_(Category.user_id == user_id, Category.is_default == True)
    ).order_by(Category.name.asc()).all()

@income_bp.route('/')
@login_required
def index():
    user = get_current_user()

    page = request.args.get('page', 1, type=int)
    per_page = 10
    search = request.args.get('search', '').strip()
    category_id = request.args.get('category_id', type=int)
    start_date = request.args.get('start_date', '').strip()
    end_date = request.args.get('end_date', '').strip()
    payment_method = request.args.get('payment_method', '').strip()

    query = Income.query.filter_by(user_id=user.id)

    if search:
        query = query.filter(
            or_(
                Income.source_title.ilike(f'%{search}%'),
                Income.description.ilike(f'%{search}%')
            )
        )

    if category_id:
        query = query.filter(Income.category_id == category_id)

    if start_date:
        try:
            s_date = datetime.strptime(start_date, '%Y-%m-%d').date()
            query = query.filter(Income.date >= s_date)
        except ValueError:
            pass

    if end_date:
        try:
            e_date = datetime.strptime(end_date, '%Y-%m-%d').date()
            query = query.filter(Income.date <= e_date)
        except ValueError:
            pass

    if payment_method:
        query = query.filter(Income.payment_method == payment_method)

    total_filtered_amount = sum((inc.amount for inc in query.all()), Decimal('0.00'))

    pagination = query.order_by(Income.date.desc(), Income.id.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    incomes = pagination.items

    categories = get_user_income_categories(user.id)
    payment_methods = ['Bank Transfer', 'Direct Deposit', 'Cash', 'Cheque', 'UPI / Online']

    return render_template(
        'income.html',
        incomes=incomes,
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

@income_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    user = get_current_user()
    categories = get_user_income_categories(user.id)
    payment_methods = ['Bank Transfer', 'Direct Deposit', 'Cash', 'Cheque', 'UPI / Online']

    if request.method == 'POST':
        source_title = request.form.get('source_title', '').strip()
        amount_str = request.form.get('amount', '').strip()
        category_id = request.form.get('category_id', type=int)
        income_date_str = request.form.get('date', '').strip()
        payment_method = request.form.get('payment_method', 'Bank Transfer')
        description = request.form.get('description', '').strip()

        errors = []
        if not source_title:
            errors.append("Income Source Title is required.")
        
        try:
            amount = Decimal(amount_str)
            if amount <= 0:
                errors.append("Amount must be greater than zero.")
        except Exception:
            errors.append("Please enter a valid monetary amount.")

        try:
            income_date = datetime.strptime(income_date_str, '%Y-%m-%d').date()
        except Exception:
            errors.append("Please enter a valid date (YYYY-MM-DD).")

        if errors:
            for err in errors:
                flash(err, 'danger')
            return render_template(
                'add_income.html',
                categories=categories,
                payment_methods=payment_methods,
                source_title=source_title,
                amount=amount_str,
                category_id=category_id,
                date=income_date_str,
                payment_method=payment_method,
                description=description
            )

        try:
            new_income = Income(
                user_id=user.id,
                category_id=category_id,
                source_title=source_title,
                amount=amount,
                date=income_date,
                payment_method=payment_method,
                description=description
            )
            db.session.add(new_income)
            db.session.commit()

            flash(f"Income '{source_title}' for {user.currency}{amount:.2f} logged successfully!", 'success')
            return redirect(url_for('income.index'))
        except Exception as e:
            db.session.rollback()
            flash("Failed to log income. Please try again.", 'danger')

    today_str = date.today().strftime('%Y-%m-%d')
    return render_template(
        'add_income.html',
        categories=categories,
        payment_methods=payment_methods,
        date=today_str
    )

@income_bp.route('/edit/<int:income_id>', methods=['GET', 'POST'])
@login_required
def edit(income_id):
    user = get_current_user()
    income = Income.query.filter_by(id=income_id, user_id=user.id).first_or_404()
    categories = get_user_income_categories(user.id)
    payment_methods = ['Bank Transfer', 'Direct Deposit', 'Cash', 'Cheque', 'UPI / Online']

    if request.method == 'POST':
        source_title = request.form.get('source_title', '').strip()
        amount_str = request.form.get('amount', '').strip()
        category_id = request.form.get('category_id', type=int)
        income_date_str = request.form.get('date', '').strip()
        payment_method = request.form.get('payment_method', 'Bank Transfer')
        description = request.form.get('description', '').strip()

        errors = []
        if not source_title:
            errors.append("Income Source Title is required.")
        
        try:
            amount = Decimal(amount_str)
            if amount <= 0:
                errors.append("Amount must be greater than zero.")
        except Exception:
            errors.append("Please enter a valid monetary amount.")

        try:
            income_date = datetime.strptime(income_date_str, '%Y-%m-%d').date()
        except Exception:
            errors.append("Please enter a valid date (YYYY-MM-DD).")

        if errors:
            for err in errors:
                flash(err, 'danger')
            return render_template(
                'edit_income.html',
                income=income,
                categories=categories,
                payment_methods=payment_methods
            )

        try:
            income.source_title = source_title
            income.amount = amount
            income.category_id = category_id
            income.date = income_date
            income.payment_method = payment_method
            income.description = description
            db.session.commit()

            flash(f"Income '{source_title}' updated successfully!", 'success')
            return redirect(url_for('income.index'))
        except Exception as e:
            db.session.rollback()
            flash("Error updating income record.", 'danger')

    return render_template(
        'edit_income.html',
        income=income,
        categories=categories,
        payment_methods=payment_methods
    )

@income_bp.route('/delete/<int:income_id>', methods=['POST'])
@login_required
def delete(income_id):
    user = get_current_user()
    income = Income.query.filter_by(id=income_id, user_id=user.id).first_or_404()
    title = income.source_title
    try:
        db.session.delete(income)
        db.session.commit()
        flash(f"Income '{title}' has been deleted.", 'info')
    except Exception as e:
        db.session.rollback()
        flash("Failed to delete income record.", 'danger')

    return redirect(request.referrer or url_for('income.index'))
