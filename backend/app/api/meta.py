from fastapi import APIRouter

from app.config import get_settings
from app.registry.codes import (
    ACCOUNT_GROUP_KINDS,
    CUSTOM_FIELD_TYPES,
    GOAL_METRIC_TYPES,
    NAVIGATION_TABS,
    REPEAT_FREQUENCIES,
    TRANSACTION_TYPES,
)
from app.registry.features import FEATURE_MODULES
from app.registry.settings import SETTINGS_REGISTRY

router = APIRouter(tags=["meta"])


@router.get("/meta")
def get_meta():
    settings = get_settings()
    return {
        "version": settings.app_version,
        "navigation": NAVIGATION_TABS,
        "settings_registry": SETTINGS_REGISTRY,
        "features": FEATURE_MODULES,
        "codes": {
            "transaction_types": TRANSACTION_TYPES,
            "account_group_kinds": ACCOUNT_GROUP_KINDS,
            "repeat_frequencies": REPEAT_FREQUENCIES,
            "custom_field_types": CUSTOM_FIELD_TYPES,
            "goal_metric_types": GOAL_METRIC_TYPES,
        },
        "capabilities": {
            "google_maps_configured": bool(settings.google_maps_api_key),
            "secondary_backup_mounted": bool(settings.secondary_backup_dir),
        },
    }
