from datetime import datetime, timezone
from . import db

def utc_now():
    return datetime.now(timezone.utc)

class Budget(db.Model):
    __tablename__ = 'budgets'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id', ondelete='CASCADE'), nullable=True)
    month = db.Column(db.Integer, nullable=False)
    year = db.Column(db.Integer, nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    updated_at = db.Column(db.DateTime, nullable=False, default=utc_now, onupdate=utc_now)

    __table_args__ = (
        db.UniqueConstraint('user_id', 'category_id', 'month', 'year', name='uk_user_cat_month_year'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'category_id': self.category_id,
            'category_name': self.category.name if self.category else 'Overall Monthly Budget',
            'category_icon': self.category.icon if self.category else 'fa-wallet',
            'category_color': self.category.color if self.category else '#4f46e5',
            'month': self.month,
            'year': self.year,
            'amount': float(self.amount)
        }

    def __repr__(self):
        return f"<Budget {self.year}-{self.month} Cat:{self.category_id}: {self.amount}>"
