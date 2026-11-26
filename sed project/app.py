import os
from flask import Flask, render_template, g, session
from config import config_dict
from models import db, User
from utils import get_current_user
from database.db_helper import ensure_database_exists, seed_default_categories
from routes import (
    auth_bp,
    dashboard_bp,
    expenses_bp,
    income_bp,
    budgets_bp,
    analytics_bp,
    reports_bp,
    categories_bp,
    settings_bp
)

def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config_dict.get(config_name, config_dict['default']))

    # If configured for MySQL, check accessibility; fall back gracefully to SQLite if MySQL is offline
    if not app.config.get('TESTING') and app.config.get('SQLALCHEMY_DATABASE_URI', '').startswith('mysql'):
        db_created, msg = ensure_database_exists(app.config)
        if not db_created:
            sqlite_dir = os.path.join(app.root_path, 'database')
            os.makedirs(sqlite_dir, exist_ok=True)
            sqlite_path = os.path.join(sqlite_dir, 'personal_expense_tracker.db')
            print(f"[MySQL Notice] MySQL server is not reachable ({msg}).")
            print(f"[Auto-Fallback] Switched to local SQLite database: database/personal_expense_tracker.db")
            app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{sqlite_path}"
            app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {}

    # Initialize SQLAlchemy
    db.init_app(app)

    # Register Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(expenses_bp)
    app.register_blueprint(income_bp)
    app.register_blueprint(budgets_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(categories_bp)
    app.register_blueprint(settings_bp)

    # Context Processors (available globally in all Jinja templates)
    @app.context_processor
    def inject_user_and_globals():
        user = get_current_user()
        currency_symbol = user.currency if user else '$'
        theme = user.theme_preference if user else 'light'
        return dict(
            current_user=user,
            user_currency=currency_symbol,
            user_theme=theme
        )

    # Custom Jinja Template Filters
    @app.template_filter('currency')
    def filter_currency(value, symbol=None):
        if value is None:
            value = 0.0
        try:
            val = float(value)
            if symbol is None:
                user = get_current_user()
                symbol = user.currency if user else '$'
            return f"{symbol}{val:,.2f}"
        except (ValueError, TypeError):
            return str(value)

    @app.template_filter('format_date')
    def filter_format_date(value, fmt='%b %d, %Y'):
        if not value:
            return ''
        try:
            return value.strftime(fmt)
        except Exception:
            return str(value)

    # Error Handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('errors/500.html'), 500

    # Auto database preparation inside application context
    with app.app_context():
        if not app.config.get('TESTING'):
            try:
                uri = app.config.get('SQLALCHEMY_DATABASE_URI', '')
                if uri.startswith('mysql'):
                    db_created, msg = ensure_database_exists(app.config)
                    if db_created:
                        db.create_all()
                        seed_default_categories()
                        print(f"[MySQL Database] Ready: {msg}")
                else:
                    db.create_all()
                    seed_default_categories()
                    # Auto-seed demo user if database was just initialized
                    try:
                        from database.seed_demo_data import seed_demo_user_and_data
                        if not User.query.filter_by(username='alex_cs').first():
                            seed_demo_user_and_data(app)
                    except Exception as seed_err:
                        print(f"[Demo Data Notice] {seed_err}")
                    print(f"[Database Ready] Tables and categories initialized successfully.")
            except Exception as e:
                print(f"[Database Initialization Notice] {e}")

    return app

app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
