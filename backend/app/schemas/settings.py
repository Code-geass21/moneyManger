from typing import Any

from pydantic import BaseModel


class SettingsPatchRequest(BaseModel):
    values: dict[str, Any]
