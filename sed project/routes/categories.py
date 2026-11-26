from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy import or_
from models import db, Category, Expense, Income
from utils import login_required, get_current_user

categories_bp = Blueprint('categories', __name__, url_prefix='/categories')

@categories_bp.route('/')
@login_required
def index():
    user = get_current_user()

    # System default categories
    default_expense_cats = Category.query.filter_by(is_default=True, type='expense').order_by(Category.name.asc()).all()
    default_income_cats = Category.query.filter_by(is_default=True, type='income').order_by(Category.name.asc()).all()

    # User's custom categories
    custom_expense_cats = Category.query.filter_by(user_id=user.id, type='expense').order_by(Category.name.asc()).all()
    custom_income_cats = Category.query.filter_by(user_id=user.id, type='income').order_by(Category.name.asc()).all()

    # Available Font Awesome icons for selection
    icon_options = [
        'fa-utensils', 'fa-car', 'fa-graduation-cap', 'fa-bag-shopping',
        'fa-film', 'fa-heart-pulse', 'fa-file-invoice-dollar', 'fa-plane-departure',
        'fa-money-bill-wave', 'fa-laptop-code', 'fa-chart-line', 'fa-briefcase',
        'fa-gift', 'fa-house', 'fa-dumbbell', 'fa-gamepad', 'fa-coffee',
        'fa-paw', 'fa-shirt', 'fa-shield-halved', 'fa-book', 'fa-wallet', 'fa-tags'
    ]

    return render_template(
        'categories.html',
        default_expense_cats=default_expense_cats,
        default_income_cats=default_income_cats,
        custom_expense_cats=custom_expense_cats,
        custom_income_cats=custom_income_cats,
        icon_options=icon_options
    )

@categories_bp.route('/add', methods=['POST'])
@login_required
def add():
    user = get_current_user()
    name = request.form.get('name', '').strip()
    cat_type = request.form.get('type', 'expense')
    icon = request.form.get('icon', 'fa-tags').strip()
    color = request.form.get('color', '#4f46e5').strip()

    if not name:
        flash("Category name is required.", 'danger')
        return redirect(url_for('categories.index'))

    if cat_type not in ['expense', 'income']:
        cat_type = 'expense'

    # Check if category with same name already exists for this user or in defaults
    existing = Category.query.filter(
        Category.name.ilike(name),
        Category.type == cat_type,
        or_(Category.user_id == user.id, Category.is_default == True)
    ).first()

    if existing:
        flash(f"A category named '{name}' already exists.", 'warning')
        return redirect(url_for('categories.index'))

    try:
        new_cat = Category(
            user_id=user.id,
            name=name,
            type=cat_type,
            icon=icon,
            color=color,
            is_default=False
        )
        db.session.add(new_cat)
        db.session.commit()
        flash(f"Custom category '{name}' created successfully!", 'success')
    except Exception as e:
        db.session.rollback()
        flash("Failed to create category.", 'danger')

    return redirect(url_for('categories.index'))

@categories_bp.route('/edit/<int:category_id>', methods=['POST'])
@login_required
def edit(category_id):
    user = get_current_user()
    category = Category.query.filter_by(id=category_id, user_id=user.id).first_or_404()

    name = request.form.get('name', '').strip()
    icon = request.form.get('icon', category.icon).strip()
    color = request.form.get('color', category.color).strip()

    if not name:
        flash("Category name cannot be empty.", 'danger')
        return redirect(url_for('categories.index'))

    try:
        category.name = name
        category.icon = icon
        category.color = color
        db.session.commit()
        flash(f"Category '{name}' updated successfully!", 'success')
    except Exception as e:
        db.session.rollback()
        flash("Failed to update category.", 'danger')

    return redirect(url_for('categories.index'))

@categories_bp.route('/delete/<int:category_id>', methods=['POST'])
@login_required
def delete(category_id):
    user = get_current_user()
    category = Category.query.filter_by(id=category_id, user_id=user.id).first_or_404()

    if category.is_default:
        flash("Default system categories cannot be deleted.", 'danger')
        return redirect(url_for('categories.index'))

    # Check if there are expenses or income using this category
    exp_count = Expense.query.filter_by(category_id=category.id).count()
    inc_count = Income.query.filter_by(category_id=category.id).count()

    if exp_count > 0 or inc_count > 0:
        # Reassign to default 'Other' category
        default_other = Category.query.filter_by(
            is_default=True,
            name='Other Expense' if category.type == 'expense' else 'Other Income'
        ).first()

        if default_other:
            Expense.query.filter_by(category_id=category.id).update({'category_id': default_other.id})
            Income.query.filter_by(category_id=category.id).update({'category_id': default_other.id})
            db.session.commit()

    try:
        name = category.name
        db.session.delete(category)
        db.session.commit()
        flash(f"Category '{name}' has been deleted.", 'info')
    except Exception as e:
        db.session.rollback()
        flash("Failed to delete category.", 'danger')

    return redirect(url_for('categories.index'))
