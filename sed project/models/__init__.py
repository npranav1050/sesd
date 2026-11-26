from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .user import User
from .category import Category
from .expense import Expense
from .income import Income
from .budget import Budget

__all__ = ['db', 'User', 'Category', 'Expense', 'Income', 'Budget']
