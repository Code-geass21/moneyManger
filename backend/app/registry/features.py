"""Optional module feature switches controlled via the setting table."""

FEATURE_MODULES = {
    "multi_currency": {"label": "Multi-Currency Accounts & FX", "default": True},
    "map_locations": {"label": "Transaction Location Picker & Spending Map", "default": True},
    "custom_fields": {"label": "Custom Transaction Fields", "default": True},
    "decision_goals": {"label": "Decision Goals & Monthly Scoring", "default": True},
    "cards": {"label": "Credit Card Billing Cycles", "default": True},
    "installments": {"label": "Installment Splitting", "default": True},
    "notes": {"label": "Standalone Notes", "default": True},
    "photos": {"label": "Receipt & Avatar Photos", "default": True},
}
