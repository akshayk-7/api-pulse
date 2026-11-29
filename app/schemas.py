from dataclasses import field
from datetime import datetime
# pyrefly: ignore[missing-import]
from pydantic import BaseModel, Field, HttpUrl, ConfigDict


class EndpointCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    url: HttpUrl
    check_interval_seconds: int = Field(default=60,ge=10,le=3600)
    is_active: bool = True

class EndpointUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    url: HttpUrl | None = None
    check_interval_seconds: int | None=Field(default=None, ge=10, le=3600)
    is_active: bool | None = None

class EndpointResponse(BaseModel):
    id: int
    name: str
    url: str
    check_interval_seconds: int
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)