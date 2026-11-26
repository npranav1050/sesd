from datetime import datetime, timezone
from . import db

def utc_now():
    return datetime.now(timezone.utc)

class Income(db.Model):
    __tablename__ = 'income'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id', ondelete='SET NULL'), nullable=True)
    source_title = db.Column(db.String(150), nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    date = db.Column(db.Date, nullable=False, index=True)
    payment_method = db.Column(db.String(50), nullable=False, default='Bank Transfer')
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    updated_at = db.Column(db.DateTime, nullable=False, default=utc_now, onupdate=utc_now)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'category_id': self.category_id,
            'category_name': self.category.name if self.category else 'Direct Income',
            'category_icon': self.category.icon if self.category else 'fa-money-bill-wave',
            'category_color': self.category.color if self.category else '#10b981',
            'source_title': self.source_title,
            'amount': float(self.amount),
            'date': self.date.strftime('%Y-%m-%d') if self.date else '',
            'payment_method': self.payment_method,
            'description': self.description or ''
        }

    def __repr__(self):
        return f"<Income {self.source_title}: {self.amount}>"
