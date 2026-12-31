"""Immutable domain codes shared with the frontend via GET /api/meta."""

TRANSACTION_TYPES = [
    {"code": "expense", "label": "Expense", "color": "#ef5350"},
    {"code": "income", "label": "Income", "color": "#42a5f5"},
    {"code": "transfer", "label": "Transfer", "color": "#f3f4f6"},
    {"code": "balance_correction", "label": "Balance Correction", "color": "#a78bfa"},
]

ACCOUNT_GROUP_KINDS = [
    {"code": "cash", "label": "Cash"},
    {"code": "bank", "label": "Bank Accounts"},
    {"code": "card", "label": "Credit & Debit Cards"},
    {"code": "investment", "label": "Investments"},
    {"code": "loan", "label": "Loans & Debt"},
    {"code": "other", "label": "Other"},
]

REPEAT_FREQUENCIES = [
    {"code": "daily", "label": "Daily"},
    {"code": "weekly", "label": "Weekly"},
    {"code": "biweekly", "label": "Every 2 Weeks"},
    {"code": "monthly", "label": "Monthly"},
    {"code": "quarterly", "label": "Quarterly"},
    {"code": "yearly", "label": "Yearly"},
]

CUSTOM_FIELD_TYPES = [
    {"code": "text", "label": "Text"},
    {"code": "number", "label": "Number"},
    {"code": "date", "label": "Date"},
    {"code": "boolean", "label": "Yes / No"},
    {"code": "select", "label": "Dropdown Options"},
]

GOAL_METRIC_TYPES = [
    {"code": "max_category_spend", "label": "Cap Spending in a Category"},
    {"code": "max_total_expense", "label": "Cap Total Monthly Expense"},
    {"code": "min_savings_rate", "label": "Minimum Monthly Savings Rate (%)"},
    {"code": "min_income", "label": "Minimum Monthly Income"},
]

NAVIGATION_TABS = [
    {"key": "dashboard", "label": "Dashboard", "path": "/dashboard", "icon": "LayoutDashboard"},
    {"key": "transactions", "label": "Transactions", "path": "/transactions", "icon": "ReceiptText"},
    {"key": "accounts", "label": "Accounts", "path": "/accounts", "icon": "Wallet"},
    {"key": "settings", "label": "Settings", "path": "/settings", "icon": "SlidersHorizontal"},
    {"key": "logs", "label": "Logs", "path": "/logs", "icon": "ScrollText"},
    {"key": "help", "label": "Help", "path": "/help", "icon": "CircleHelp"},
]
