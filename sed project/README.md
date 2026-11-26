# Personal Expense and Budget Tracker (FinTrack Pro)
### Academic Project for Software Engineering and System Design (SESD) — B.Tech 3rd Year Computer Science

---

## 1. Project Overview & Abstract

The **Personal Expense and Budget Tracker** is a full-stack financial web application engineered according to modern Software Engineering and System Design (SESD) standards. It empowers users to monitor personal cash flows, categorize expenditures and income streams, establish flexible monthly budget limits with automated 80% and 100% threshold notifications, visualize financial habits through interactive Chart.js graphics, and export audit-ready CSV statements.

### Key Highlights:
- **Architecture**: Modular Flask Blueprints with Model-View-Controller (MVC) separation.
- **Relational Database**: Normalized MySQL database (`personal_expense_tracker`) with strict referential integrity (`ON DELETE CASCADE / SET NULL`), indexes on frequent lookup keys, and decimal precision for monetary figures.
- **Security**: Cryptographic password hashing using Werkzeug, isolated multi-tenant user sessions, input validation, and SQL injection prevention via Flask-SQLAlchemy ORM.
- **Fintech UI/UX**: Professional Dark Navy / White fintech design inspired by enterprise financial platforms, featuring a light/dark theme switch, responsive sidebar, toast alerts, and rounded metric cards.

---

## 2. Technology Stack

| Layer | Technology / Framework | Purpose |
| :--- | :--- | :--- |
| **Frontend UI** | HTML5, CSS3, JavaScript (ES6+) | Modern semantic structure and dynamic UI controls |
| **CSS Framework** | Bootstrap 5.3.2 | Grid system, responsive utility classes, and accessible modals |
| **Icons & Typography** | Font Awesome 6.5.1 & Inter Font | Consistent fintech iconography and modern typography |
| **Data Visualization** | Chart.js 4.4.1 | Interactive Line, Doughnut, and Comparative Bar charts |
| **Backend Framework** | Python 3 (Flask 3.1.3) | Application server, routing, and controller logic |
| **ORM & Connectivity** | Flask-SQLAlchemy 3.1.1 + PyMySQL 1.2.4 | Parameterized database queries and schema management |
| **Database Server** | MySQL 8.0+ / MariaDB | Relational data persistence with InnoDB engine |
| **Security & Auth** | Werkzeug Security & Flask Sessions | Secure password hashing (`scrypt`/`pbkdf2`) and session isolation |
| **Environment Config** | Python-dotenv 1.2.4 | 12-factor application secrets and configuration |

---

## 3. System Architecture & Entity-Relationship Diagram

### Architectural Diagram (MVC Pattern)
```
+-----------------------------------------------------------------------------------+
|                                  BROWSER CLIENT                                   |
|   HTML5 / CSS3 / JavaScript (Bootstrap 5.3 + Font Awesome + Chart.js Visuals)      |
+------------------------------------------+----------------------------------------+
                                           | HTTP Requests / JSON APIs
                                           v
+-----------------------------------------------------------------------------------+
|                              FLASK APPLICATION SERVER                             |
|  app.py -> Blueprint Controllers (Auth, Dashboard, Expenses, Income, Budgets,     |
|                                   Analytics, Reports, Categories, Settings)       |
+------------------------------------------+----------------------------------------+
                                           | Flask-SQLAlchemy (PyMySQL Driver)
                                           v
+-----------------------------------------------------------------------------------+
|                                  MYSQL DATABASE                                   |
|   Schema: personal_expense_tracker                                                |
|   Tables: users | categories | expenses | income | budgets                        |
+-----------------------------------------------------------------------------------+
```

### Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    users ||--o{ categories : "creates custom"
    users ||--o{ expenses : "records"
    users ||--o{ income : "logs"
    users ||--o{ budgets : "defines"
    categories ||--o{ expenses : "classifies"
    categories ||--o{ income : "categorizes"
    categories ||--o{ budgets : "assigned to"

    users {
        int id PK
        varchar username UK
        varchar email UK
        varchar password_hash
        varchar full_name
        varchar currency
        decimal monthly_budget_limit
        varchar theme_preference
        datetime created_at
        datetime updated_at
    }

    categories {
        int id PK
        int user_id FK "Nullable for system defaults"
        varchar name
        enum type "expense | income"
        varchar icon
        varchar color
        boolean is_default
        datetime created_at
    }

    expenses {
        int id PK
        int user_id FK
        int category_id FK
        varchar title
        decimal amount
        date date
        varchar payment_method
        text description
        datetime created_at
        datetime updated_at
    }

    income {
        int id PK
        int user_id FK
        int category_id FK "Nullable"
        varchar source_title
        decimal amount
        date date
        varchar payment_method
        text description
        datetime created_at
        datetime updated_at
    }

    budgets {
        int id PK
        int user_id FK
        int category_id FK "Nullable for overall budget"
        tinyint month "1 to 12"
        smallint year "e.g. 2026"
        decimal amount
        datetime created_at
        datetime updated_at
    }
```

---

## 4. Main Modules and Features

### 1. User Authentication Module
- User registration with validation (unique username, valid email, minimum 6-character password, password matching).
- Secure password hashing using Werkzeug.
- Login and logout with session persistence (`Remember me` 7-day cookie).
- Strict user data isolation: each user accesses and manipulates only their own transactions.

### 2. Dashboard Module
- Real-time financial KPI summary cards:
  - Total Monthly Income
  - Total Monthly Expenses
  - Remaining Monthly Budget
  - Current Month Savings (Income - Expenses)
- Dynamic monthly budget consumption bar with color indicators (Green < 70%, Yellow 70-80%, Warning Orange 80-99%, Danger Red >= 100%).
- Integrated threshold alerts for 80% consumption warning and 100% budget overrun.
- Recent combined transaction ledger with category badge and payment method.
- Category-wise spending breakdown with visual progress meters.

### 3. Expense Management Module
- Full CRUD operations: Add, Edit, Delete, and View expenses.
- Real-time search by title and description.
- Multi-parameter filtering by Category, Payment Method, and Date Range.
- Server-side pagination (10 items per page) and dynamic filtered total calculation.
- Modal-based delete confirmation.

### 4. Income Management Module
- Full CRUD operations for income streams.
- Source categorization (Salary, Freelance, Investment, Business, Allowance, etc.).
- Deposit method tracking (Bank Transfer, Direct Deposit, UPI, Cash, Cheque).
- Date range and keyword filtering.

### 5. Monthly Budget Management Module
- Set overall monthly spending limits.
- Set category-specific spending caps (e.g., Food: $600, Entertainment: $200).
- Automatic calculation of spent vs. remaining funds per category.
- **80% Budget Warning**: Triggers an alert when 80% of a category limit is reached.
- **100% Exceeded Alert**: Alerts user when a category budget has been breached.

### 6. Spending Analytics Module (Chart.js)
1. **Monthly Expense Trend**: Line chart with cubic bezier smoothing and gradient fill showing daily spend.
2. **Category-wise Spending**: Interactive Doughnut chart displaying percentage distribution by category.
3. **Income vs. Expenses**: Grouped Bar chart comparing income and expenses over the preceding 6 months.
4. **Budget vs. Actual Spending**: Comparative Bar chart juxtaposing budget limits against actual money spent.
- Dedicated REST API endpoints returning real aggregated MySQL data.

### 7. Category Management Module
- 15 standard system default categories (9 expense categories and 6 income categories).
- User custom category creation with custom color picker and Font Awesome icon picker.
- Protection against deletion of system default categories.
- Safe deletion of custom categories with transaction reassignment.

### 8. Financial Reports & Export Module
- Period presets (Daily, Weekly, Monthly) and Custom Date Range picker.
- Summary financial metrics (Total Income, Total Expenses, Net Savings, Savings Rate, Daily Average Spend, Largest Expense).
- Category and Payment Method breakdown tables.
- **Export to CSV**: Generates an audit-ready CSV file formatted with UTF-8 BOM encoding for seamless Microsoft Excel compatibility.

### 9. Account Settings & Demo Generator
- Profile editing (Full Name, Email).
- Primary Currency Symbol selection ($, ₹, €, £, ¥, C$, A$, etc.).
- Light / Dark mode toggle (persisted to database and browser).
- **One-Click Demo Data Generator**: Instantly generates 20+ realistic transactions, 6-month trends, and budget warnings for academic project evaluation.
- Safe data reset option.

---

## 5. Project Folder Structure

```
personal_expense_tracker/
├── app.py                      # Main Flask application factory & filters
├── config.py                   # Environment configuration & MySQL connection string
├── utils.py                    # Auth decorator (@login_required) and user helpers
├── requirements.txt            # Python dependencies list
├── .env.example                # Sample environment configuration file
├── .env                        # Local database credentials and app secrets
├── init_db.py                  # Standalone MySQL database initializer script
├── README.md                   # Complete academic documentation
├── database/
│   ├── schema.sql              # Normalized MySQL DDL & default category seeds
│   ├── db_helper.py            # MySQL database connection & category seeder
│   └── seed_demo_data.py       # Realistic transaction generator
├── models/
│   ├── __init__.py             # SQLAlchemy instance and model exports
│   ├── user.py                 # User table model & password hashing
│   ├── category.py             # Category table model
│   ├── expense.py              # Expense table model
│   ├── income.py               # Income table model
│   └── budget.py               # Budget table model
├── routes/
│   ├── __init__.py             # Blueprint exports
│   ├── auth.py                 # Registration, login, logout
│   ├── dashboard.py            # Dashboard metrics and calculations
│   ├── expenses.py             # Expense CRUD, search, filter, pagination
│   ├── income.py               # Income CRUD, source categories
│   ├── budgets.py              # Budget targets, 80% & 100% threshold logic
│   ├── analytics.py            # Chart.js JSON API endpoints
│   ├── reports.py              # Reports calculation & CSV export
│   ├── categories.py           # Category manager
│   └── settings.py             # Profile, currency, password, demo data
├── static/
│   ├── css/
│   │   └── style.css           # Premium fintech styling & dark navy theme
│   └── js/
│       ├── main.js             # Theme toggle, sidebar collapse, tooltips
│       └── charts.js           # Chart.js initialization & responsive redraw
├── templates/
│   ├── base.html               # Master layout with sidebar & topbar
│   ├── login.html              # Sign-in page
│   ├── register.html           # User registration page
│   ├── dashboard.html          # Financial summary dashboard
│   ├── expenses.html           # Expenses ledger with search & filters
│   ├── add_expense.html        # New expense form
│   ├── edit_expense.html       # Edit expense form
│   ├── income.html             # Income records ledger
│   ├── add_income.html         # New income form
│   ├── edit_income.html        # Edit income form
│   ├── budgets.html            # Monthly budget targets & progress
│   ├── analytics.html          # Interactive charts page
│   ├── reports.html            # Statements & CSV export page
│   ├── categories.html         # Custom category manager
│   ├── settings.html           # Profile & preference settings
│   └── errors/
│       ├── 404.html            # Custom 404 Not Found error page
│       └── 500.html            # Custom 500 Internal Error page
└── tests/
    └── test_app.py             # Automated unit & integration test suite (8 test cases)
```

---

## 6. Setup and Installation Guide (Beginner-Friendly for VS Code)

Follow these step-by-step instructions to run the project in VS Code:

### Step 1: Open Project in VS Code
1. Launch **Visual Studio Code**.
2. Go to **File -> Open Folder...** and select the folder `sed project`.
3. Open a terminal inside VS Code by pressing ``Ctrl + ` `` (Backtick) or selecting **Terminal -> New Terminal** from the menu.

---

### Step 2: Create and Activate Python Virtual Environment
In the VS Code terminal (PowerShell or Command Prompt):

```powershell
# Create virtual environment named venv
python -m venv venv

# Activate on Windows (PowerShell)
.\venv\Scripts\Activate.ps1

# (If PowerShell gives an execution policy error, run this first:
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process)
```

---

### Step 3: Install Required Dependencies
Run:

```powershell
pip install -r requirements.txt
```

---

### Step 4: Configure MySQL Database

#### Option A: Using XAMPP (Simplest for Academic Projects)
1. Launch **XAMPP Control Panel**.
2. Click **Start** next to **MySQL** (and **Apache** if you want to use phpMyAdmin).
3. The default XAMPP MySQL user is `root` with **no password** on port `3306`.
4. Your `.env` file should look like this:
   ```env
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=
   DB_NAME=personal_expense_tracker
   ```

#### Option B: Using Official MySQL Server (MySQL Installer / Workbench)
1. Ensure the MySQL Server service is running (Port 3306).
2. Open your `.env` file and set your MySQL root password:
   ```env
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=YourMySQLPasswordHere
   DB_NAME=personal_expense_tracker
   ```

---

### Step 5: Initialize the Database and Seed Tables
Run the automated initialization script:

```powershell
python init_db.py
```

This script will:
1. Connect to MySQL and automatically execute `CREATE DATABASE IF NOT EXISTS personal_expense_tracker`.
2. Generate all normalized tables (`users`, `categories`, `expenses`, `income`, `budgets`).
3. Seed standard default categories (Food, Transportation, Education, Shopping, Entertainment, Healthcare, Utilities, Travel, Other).
4. Populate a realistic demo account (`alex_cs` / `Demo@123`) with multi-month transactions so you can immediately see a populated dashboard!

*(Alternative manual method: Open MySQL Workbench or phpMyAdmin and execute the SQL script in `database/schema.sql`)*

---

### Step 6: Run the Flask Web Application
Run:

```powershell
python app.py
```

You will see:
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

Open your browser and navigate to:
```
http://127.0.0.1:5000
```

---

## 7. Login Credentials & Testing Walkthrough

### Pre-Configured Demo Account:
- **Username / Email**: `alex_cs` or `alex@student.edu`
- **Password**: `Demo@123`

You can also click **"Create a New Account"** on the login screen to register your own custom user account!

### Verification Checklist:
- [x] **User Registration**: Register a new user with custom currency (e.g. `₹` INR or `$` USD).
- [x] **Login / Logout**: Verify session establishment and redirection.
- [x] **Add Expense**: Log a new transaction under "Food & Dining" or any other category.
- [x] **Add Income**: Log a salary or freelance deposit.
- [x] **Dashboard Check**: Watch the summary cards, remaining budget, and savings recalculate instantly.
- [x] **80% Budget Warning**: Navigate to **Budgets**, set a category budget lower than your expenses, and observe the yellow warning banner appear.
- [x] **Analytics**: View the 4 interactive Chart.js charts updating dynamically.
- [x] **Export CSV**: Navigate to **Reports** and click **Export CSV Report** to download an Excel-compatible statement.
- [x] **Light/Dark Mode**: Click the sun/moon icon in the top right to toggle between fintech navy dark mode and clean light mode.

---

## 8. Running the Automated Test Suite

To verify all system modules, validation rules, budget thresholds, data isolation, and API endpoints, run:

```powershell
python -m unittest tests/test_app.py -v
```

Output:
```
test_01_user_registration ... ok
test_02_user_login_and_logout ... ok
test_03_expense_crud ... ok
test_04_income_crud ... ok
test_05_budgets_and_warnings ... ok
test_06_user_data_isolation ... ok
test_07_analytics_apis_and_csv_export ... ok
test_08_custom_categories ... ok
----------------------------------------------------------------------
Ran 8 tests in 1.244s

OK
```

---

## 9. Academic Review & Viva Q&A Guide

Below are the most frequent Software Engineering & System Design questions asked by examiners and how this project satisfies them:

1. **How is data normalized in your database?**
   - The database is in **Third Normal Form (3NF)**. User credentials, categories, expenses, incomes, and budgets are divided into dedicated entities linked via Foreign Keys (`user_id`, `category_id`), removing transitive dependencies and data redundancy.

2. **How does the system ensure multi-user data privacy?**
   - Every database query for expenses, incomes, and budgets strictly enforces `WHERE user_id = current_user.id`. The unit test `test_06_user_data_isolation` explicitly proves that User B cannot read, edit, or delete records belonging to User A (returning HTTP 404).

3. **How is SQL Injection prevented?**
   - All database queries are executed through SQLAlchemy ORM, which automatically parameterizes SQL statements, completely neutralizing SQL injection risks.

4. **How are passwords secured?**
   - Passwords are never stored in plain text. They are hashed using Werkzeug's cryptographic one-way hashing function with individual salts.

5. **How does the budget warning algorithm work?**
   - When the user records expenses, the system aggregates `SUM(amount)` for the current month. If `(spent / budget) * 100 >= 80%`, the system generates a warning state (`status = 'warning'`). If `spent > budget`, it escalates to an exceeded alert (`status = 'danger'`).
