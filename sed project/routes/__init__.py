from .auth import auth_bp
from .dashboard import dashboard_bp
from .expenses import expenses_bp
from .income import income_bp
from .budgets import budgets_bp
from .analytics import analytics_bp
from .reports import reports_bp
from .categories import categories_bp
from .settings import settings_bp

__all__ = [
    'auth_bp',
    'dashboard_bp',
    'expenses_bp',
    'income_bp',
    'budgets_bp',
    'analytics_bp',
    'reports_bp',
    'categories_bp',
    'settings_bp'
]
