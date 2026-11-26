import os
import unittest
from datetime import date, datetime
from decimal import Decimal
from app import create_app
from models import db, User, Category, Expense, Income, Budget
from database.db_helper import seed_default_categories

class TestExpenseTracker(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app('testing')
        cls.client = cls.app.test_client()

    def setUp(self):
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()
            seed_default_categories()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_01_user_registration(self):
        """Test user registration and input validations."""
        response = self.client.post('/register', data={
            'full_name': 'Test User',
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'password123',
            'confirm_password': 'password123',
            'currency': '$'
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Welcome, Test User', response.data)

        # Check in DB
        with self.app.app_context():
            user = User.query.filter_by(username='testuser').first()
            self.assertIsNotNone(user)
            self.assertTrue(user.check_password('password123'))
            self.assertFalse(user.check_password('wrongpassword'))

    def test_02_user_login_and_logout(self):
        """Test secure login and logout."""
        # Create user
        with self.app.app_context():
            u = User(username='loginuser', email='login@example.com', full_name='Login Tester')
            u.set_password('Secret@123')
            db.session.add(u)
            db.session.commit()

        # Login with valid credentials
        res = self.client.post('/login', data={
            'login_identifier': 'loginuser',
            'password': 'Secret@123'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Welcome back', res.data)

        # Logout
        res_logout = self.client.get('/logout', follow_redirects=True)
        self.assertIn(b'logged out successfully', res_logout.data)

    def test_03_expense_crud(self):
        """Test adding, editing, and deleting expenses."""
        with self.app.app_context():
            u = User(username='expuser', email='exp@example.com', full_name='Exp User')
            u.set_password('Pass@123')
            db.session.add(u)
            db.session.commit()
            uid = u.id
            cat = Category.query.filter_by(name='Food & Dining').first()
            cid = cat.id

        with self.client.session_transaction() as sess:
            sess['user_id'] = uid

        # 1. Add Expense
        res = self.client.post('/expenses/add', data={
            'title': 'Dinner at Italian Bistro',
            'amount': '45.50',
            'category_id': cid,
            'date': '2026-11-21',
            'payment_method': 'Credit Card',
            'description': 'Pasta and gelato'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Dinner at Italian Bistro', res.data)

        with self.app.app_context():
            exp = Expense.query.filter_by(user_id=uid).first()
            self.assertIsNotNone(exp)
            self.assertEqual(exp.amount, Decimal('45.50'))
            exp_id = exp.id

        # 2. Edit Expense
        res_edit = self.client.post(f'/expenses/edit/{exp_id}', data={
            'title': 'Dinner at Italian Bistro (Updated)',
            'amount': '55.00',
            'category_id': cid,
            'date': '2026-11-21',
            'payment_method': 'Credit Card',
            'description': 'Updated with tip'
        }, follow_redirects=True)
        self.assertEqual(res_edit.status_code, 200)
        self.assertIn(b'updated successfully', res_edit.data)

        with self.app.app_context():
            exp = db.session.get(Expense, exp_id)
            self.assertEqual(exp.amount, Decimal('55.00'))
            self.assertEqual(exp.title, 'Dinner at Italian Bistro (Updated)')

        # 3. Delete Expense
        res_del = self.client.post(f'/expenses/delete/{exp_id}', follow_redirects=True)
        self.assertEqual(res_del.status_code, 200)

        with self.app.app_context():
            exp = db.session.get(Expense, exp_id)
            self.assertIsNone(exp)

    def test_04_income_crud(self):
        """Test adding, editing, and deleting income records."""
        with self.app.app_context():
            u = User(username='incuser', email='inc@example.com', full_name='Inc User')
            u.set_password('Pass@123')
            db.session.add(u)
            db.session.commit()
            uid = u.id
            cat = Category.query.filter_by(name='Salary').first()
            cid = cat.id

        with self.client.session_transaction() as sess:
            sess['user_id'] = uid

        # 1. Add Income
        res = self.client.post('/income/add', data={
            'source_title': 'Monthly Software Developer Salary',
            'amount': '3500.00',
            'category_id': cid,
            'date': '2026-11-01',
            'payment_method': 'Direct Deposit',
            'description': 'November salary'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'logged successfully', res.data)

        with self.app.app_context():
            inc = Income.query.filter_by(user_id=uid).first()
            self.assertIsNotNone(inc)
            self.assertEqual(inc.amount, Decimal('3500.00'))
            inc_id = inc.id

        # 2. Edit Income
        res_edit = self.client.post(f'/income/edit/{inc_id}', data={
            'source_title': 'Monthly Software Developer Salary (With Bonus)',
            'amount': '3800.00',
            'category_id': cid,
            'date': '2026-11-01',
            'payment_method': 'Direct Deposit',
            'description': 'Salary + bonus'
        }, follow_redirects=True)
        self.assertEqual(res_edit.status_code, 200)

        with self.app.app_context():
            inc = db.session.get(Income, inc_id)
            self.assertEqual(inc.amount, Decimal('3800.00'))

        # 3. Delete Income
        res_del = self.client.post(f'/income/delete/{inc_id}', follow_redirects=True)
        self.assertEqual(res_del.status_code, 200)

        with self.app.app_context():
            inc = db.session.get(Income, inc_id)
            self.assertIsNone(inc)

    def test_05_budgets_and_warnings(self):
        """Test setting budgets and verifying warning (80%) and exceeded (100%) thresholds."""
        with self.app.app_context():
            u = User(username='buser', email='b@example.com', full_name='Budget Tester')
            u.set_password('Pass@123')
            db.session.add(u)
            db.session.commit()
            uid = u.id
            food_cat = Category.query.filter_by(name='Food & Dining').first().id

        with self.client.session_transaction() as sess:
            sess['user_id'] = uid

        # Set Overall Monthly Budget: $1000 for Nov 2026
        res_b = self.client.post('/budgets/set', data={
            'budget_type': 'overall',
            'month': 11,
            'year': 2026,
            'amount': '1000.00'
        }, follow_redirects=True)
        self.assertEqual(res_b.status_code, 200)

        # Set Food Category Budget: $300 for Nov 2026
        res_cb = self.client.post('/budgets/set', data={
            'budget_type': 'category',
            'category_id': food_cat,
            'month': 11,
            'year': 2026,
            'amount': '300.00'
        }, follow_redirects=True)
        self.assertEqual(res_cb.status_code, 200)

        # Add expense of $250 in Food (which is 83.3% of $300 -> Warning >= 80%)
        self.client.post('/expenses/add', data={
            'title': 'Bulk Groceries',
            'amount': '250.00',
            'category_id': food_cat,
            'date': '2026-11-10',
            'payment_method': 'Credit Card',
            'description': ''
        })

        # Check budgets page
        res_page = self.client.get('/budgets/?month=11&year=2026')
        self.assertEqual(res_page.status_code, 200)
        self.assertIn(b'>= 80% Warning', res_page.data)

        # Add another $100 in Food (Spent is now $350 > $300 -> Exceeded)
        self.client.post('/expenses/add', data={
            'title': 'Restaurant Dinner',
            'amount': '100.00',
            'category_id': food_cat,
            'date': '2026-11-15',
            'payment_method': 'Credit Card',
            'description': ''
        })

        res_page2 = self.client.get('/budgets/?month=11&year=2026')
        self.assertIn(b'Exceeded', res_page2.data)

    def test_06_user_data_isolation(self):
        """Ensure User A cannot view or modify User B's financial data."""
        with self.app.app_context():
            user_a = User(username='usera', email='a@example.com', full_name='User A')
            user_a.set_password('Pass@123')
            user_b = User(username='userb', email='b@example.com', full_name='User B')
            user_b.set_password('Pass@123')
            db.session.add_all([user_a, user_b])
            db.session.commit()

            cat_id = Category.query.first().id
            exp_a = Expense(user_id=user_a.id, category_id=cat_id, title='Confidential A', amount=Decimal('999.00'), date=date.today())
            db.session.add(exp_a)
            db.session.commit()
            exp_a_id = exp_a.id
            user_b_id = user_b.id

        # Log in as User B
        with self.client.session_transaction() as sess:
            sess['user_id'] = user_b_id

        # User B views expense list - must NOT see User A's expense
        res = self.client.get('/expenses/')
        self.assertNotIn(b'Confidential A', res.data)

        # User B attempts to edit User A's expense - must return 404
        res_edit = self.client.get(f'/expenses/edit/{exp_a_id}')
        self.assertEqual(res_edit.status_code, 404)

        # User B attempts to delete User A's expense - must return 404
        res_del = self.client.post(f'/expenses/delete/{exp_a_id}')
        self.assertEqual(res_del.status_code, 404)

        # Verify expense still exists in DB
        with self.app.app_context():
            exp = db.session.get(Expense, exp_a_id)
            self.assertIsNotNone(exp)

    def test_07_analytics_apis_and_csv_export(self):
        """Test Chart.js JSON APIs and CSV statement export."""
        with self.app.app_context():
            u = User(username='analyticsuser', email='an@example.com', full_name='Analytics Tester')
            u.set_password('Pass@123')
            db.session.add(u)
            db.session.commit()
            uid = u.id

            cat = Category.query.filter_by(name='Shopping').first()
            exp = Expense(user_id=uid, category_id=cat.id, title='Headphones', amount=Decimal('120.00'), date=date(2026, 11, 5))
            inc = Income(user_id=uid, source_title='Freelance Contract', amount=Decimal('800.00'), date=date(2026, 11, 2))
            db.session.add_all([exp, inc])
            db.session.commit()

        with self.client.session_transaction() as sess:
            sess['user_id'] = uid

        # Test Monthly Trend API
        res_trend = self.client.get('/analytics/api/monthly-trend?year=2026&month=11')
        self.assertEqual(res_trend.status_code, 200)
        data = res_trend.get_json()
        self.assertIn('labels', data)
        self.assertIn('data', data)
        self.assertEqual(data['data'][4], 120.0)  # Day 5 index 4

        # Test Category Spending API
        res_cat = self.client.get('/analytics/api/category-spending?year=2026&month=11')
        self.assertEqual(res_cat.status_code, 200)
        cat_data = res_cat.get_json()
        self.assertIn('Shopping', cat_data['labels'])
        self.assertEqual(cat_data['total'], 120.0)

        # Test CSV Export
        res_csv = self.client.get('/reports/export/csv?type=all')
        self.assertEqual(res_csv.status_code, 200)
        self.assertEqual(res_csv.mimetype, 'text/csv')
        self.assertIn(b'Headphones', res_csv.data)
        self.assertIn(b'Freelance Contract', res_csv.data)

    def test_08_custom_categories(self):
        """Test creating custom category and default category protection."""
        with self.app.app_context():
            u = User(username='catuser', email='cat@example.com', full_name='Category Tester')
            u.set_password('Pass@123')
            db.session.add(u)
            db.session.commit()
            uid = u.id

        with self.client.session_transaction() as sess:
            sess['user_id'] = uid

        # 1. Create custom category
        res = self.client.post('/categories/add', data={
            'name': 'Gym & Fitness',
            'type': 'expense',
            'icon': 'fa-dumbbell',
            'color': '#10b981'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Gym & Fitness', res.data)

        with self.app.app_context():
            cat = Category.query.filter_by(name='Gym & Fitness', user_id=uid).first()
            self.assertIsNotNone(cat)
            self.assertEqual(cat.icon, 'fa-dumbbell')
            cat_id = cat.id

        # 2. Try to delete system default category -> must be protected
        with self.app.app_context():
            default_cat = Category.query.filter_by(is_default=True).first()
            default_id = default_cat.id

        res_def = self.client.post(f'/categories/delete/{default_id}', follow_redirects=True)
        # Should return 404 because query filters by user_id = uid (system defaults have user_id = None)
        self.assertEqual(res_def.status_code, 404)

        # 3. Delete custom category
        res_del = self.client.post(f'/categories/delete/{cat_id}', follow_redirects=True)
        self.assertEqual(res_del.status_code, 200)
        with self.app.app_context():
            cat = db.session.get(Category, cat_id)
            self.assertIsNone(cat)

if __name__ == '__main__':
    unittest.main()
