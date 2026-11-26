from datetime import datetime, timezone
from . import db

def utc_now():
    return datetime.now(timezone.utc)

class Category(db.Model):
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=True)
    name = db.Column(db.String(50), nullable=False)
    type = db.Column(db.Enum('expense', 'income', name='category_types'), nullable=False, default='expense')
    icon = db.Column(db.String(50), nullable=False, default='fa-tags')
    color = db.Column(db.String(20), nullable=False, default='#4f46e5')
    is_default = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    # Relationships
    expenses = db.relationship('Expense', backref='category', lazy='dynamic')
    incomes = db.relationship('Income', backref='category', lazy='dynamic')
    budgets = db.relationship('Budget', backref='category', lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'icon': self.icon,
            'color': self.color,
            'is_default': self.is_default,
            'user_id': self.user_id
        }

    def __repr__(self):
        return f"<Category {self.name} ({self.type})>"
