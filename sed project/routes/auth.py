from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import db, User
from utils import get_current_user

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    # If user is already logged in, redirect to dashboard
    if 'user_id' in session:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        username = request.form.get('username', '').strip().lower()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        currency = request.form.get('currency', '$')

        # Form Validations
        errors = []
        if not full_name:
            errors.append("Full Name is required.")
        if not username or len(username) < 3:
            errors.append("Username must be at least 3 characters long.")
        if not email or '@' not in email:
            errors.append("A valid email address is required.")
        if not password or len(password) < 6:
            errors.append("Password must be at least 6 characters long.")
        if password != confirm_password:
            errors.append("Passwords do not match.")

        # Check existing username/email
        if not errors:
            if User.query.filter_by(username=username).first():
                errors.append("Username is already taken. Please choose another.")
            elif User.query.filter_by(email=email).first():
                errors.append("An account with this email already exists.")

        if errors:
            for err in errors:
                flash(err, 'danger')
            return render_template('register.html', full_name=full_name, username=username, email=email, currency=currency)

        # Create user
        try:
            new_user = User(
                full_name=full_name,
                username=username,
                email=email,
                currency=currency
            )
            new_user.set_password(password)
            db.session.add(new_user)
            db.session.commit()

            # Automatically log in the user
            session.clear()
            session['user_id'] = new_user.id
            session['username'] = new_user.username
            session.permanent = True

            flash(f"Welcome, {new_user.full_name}! Your account has been created successfully.", 'success')
            return redirect(url_for('dashboard.index'))
        except Exception as e:
            db.session.rollback()
            flash("An error occurred during registration. Please try again.", 'danger')
            return render_template('register.html', full_name=full_name, username=username, email=email, currency=currency)

    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        login_identifier = request.form.get('login_identifier', '').strip().lower()
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))

        if not login_identifier or not password:
            flash("Please enter both username/email and password.", 'warning')
            return render_template('login.html', login_identifier=login_identifier)

        # Allow login via username or email
        user = User.query.filter(
            (User.username == login_identifier) | (User.email == login_identifier)
        ).first()

        if user and user.check_password(password):
            session.clear()
            session['user_id'] = user.id
            session['username'] = user.username
            session.permanent = remember

            flash(f"Welcome back, {user.full_name}!", 'success')
            next_url = request.args.get('next')
            if next_url and next_url.startswith('/'):
                return redirect(next_url)
            return redirect(url_for('dashboard.index'))
        else:
            flash("Invalid username/email or password.", 'danger')
            return render_template('login.html', login_identifier=login_identifier)

    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out successfully.", 'info')
    return redirect(url_for('auth.login'))
