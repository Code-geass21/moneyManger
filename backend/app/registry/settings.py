"""Single source of truth for every user-configurable setting."""

from typing import Any

SETTINGS_REGISTRY: dict[str, dict[str, Any]] = {
    "month_start_day": {
        "section": "general",
        "label": "Budget Month Start Day",
        "type": "integer",
        "default": 1,
        "min": 1,
        "max": 28,
        "control": "number",
        "help": "Day of the month your budget cycle starts (1-28).",
    },
    "week_start_day": {
        "section": "general",
        "label": "Week Starts On",
        "type": "string",
        "default": "monday",
        "options": ["sunday", "monday", "saturday"],
        "control": "select",
    },
    "carry_over_enabled": {
        "section": "budget",
        "label": "Carry Over Remaining Budget to Next Month",
        "type": "boolean",
        "default": False,
        "control": "toggle",
    },
    "card_expense_timing": {
        "section": "cards",
        "label": "Count Credit Card Purchases At",
        "type": "string",
        "default": "purchase",
        "options": ["purchase", "payment"],
        "control": "select",
    },
    "language": {
        "section": "appearance",
        "label": "Language",
        "type": "string",
        "default": "en",
        "options": ["en", "ta", "hi", "ar"],
        "control": "select",
    },
    "theme_mode": {
        "section": "appearance",
        "label": "Theme Mode",
        "type": "string",
        "default": "dark",
        "options": ["dark", "light", "system"],
        "control": "select",
    },
    "accent_color": {
        "section": "appearance",
        "label": "Primary Accent Color",
        "type": "string",
        "default": "#ef5350",
        "control": "color",
    },
    "default_tab": {
        "section": "appearance",
        "label": "Default Landing Tab",
        "type": "string",
        "default": "dashboard",
        "options": ["dashboard", "transactions", "accounts"],
        "control": "select",
    },
    "map_provider": {
        "section": "maps",
        "label": "Map Provider",
        "type": "string",
        "default": "openstreetmap",
        "options": ["openstreetmap", "google_maps"],
        "control": "select",
    },
    "passcode_lock_enabled": {
        "section": "security",
        "label": "Require Passcode Lock",
        "type": "boolean",
        "default": False,
        "control": "toggle",
    },
    "fx_refresh_hours": {
        "section": "automation",
        "label": "Exchange Rate Refresh Interval (Hours)",
        "type": "integer",
        "default": 24,
        "min": 1,
        "max": 168,
        "control": "number",
    },
    "backup_interval_days": {
        "section": "backup",
        "label": "Automated Backup Interval (Days)",
        "type": "integer",
        "default": 1,
        "min": 1,
        "max": 90,
        "control": "number",
    },
    "backup_retention_count": {
        "section": "backup",
        "label": "Backups to Keep per Location",
        "type": "integer",
        "default": 14,
        "min": 1,
        "max": 365,
        "control": "number",
    },
    "secondary_backup_enabled": {
        "section": "backup",
        "label": "Also Save Backup to Secondary Host Location",
        "type": "boolean",
        "default": True,
        "control": "toggle",
    },
}


def validate_setting_value(key: str, value: Any) -> Any:
    if key not in SETTINGS_REGISTRY:
        raise ValueError(f"Unknown setting key: {key}")
    spec = SETTINGS_REGISTRY[key]
    expected = spec["type"]

    if expected == "boolean":
        if not isinstance(value, bool):
            raise ValueError(f"Setting '{key}' must be a boolean.")
    elif expected == "integer":
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"Setting '{key}' must be an integer.")
        if "min" in spec and value < spec["min"]:
            raise ValueError(f"Setting '{key}' must be >= {spec['min']}.")
        if "max" in spec and value > spec["max"]:
            raise ValueError(f"Setting '{key}' must be <= {spec['max']}.")
    elif expected == "string":
        if not isinstance(value, str):
            raise ValueError(f"Setting '{key}' must be a string.")
        if "options" in spec and value not in spec["options"]:
            raise ValueError(f"Setting '{key}' must be one of {spec['options']}.")
    return value
