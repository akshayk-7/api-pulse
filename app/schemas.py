from datetime import datetime
# pyrefly: ignore[missing-import]
from pydantic import BaseModel, Field, HttpUrl


class EndpointCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    url: HttpUrl
    check_interval_seconds: int = Field(default=60,ge=10,le=3600)
    is_active: bool = True


class EndpointResponse(BaseModel):
    id: int
    name: str
    url: str
    check_interval_seconds: int
    is_active: bool
    created_at: datetime
