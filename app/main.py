# pyrefly: ignore[missing-import]
from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import MonitoredEndpoint
from app.schemas import EndpointCreate, EndpointResponse, EndpointUpdate

# Create tables if they do not exist yet (we will switch to Alembic migrations soon)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API Pulse",
    description="API Monitoring and Performance Analytics Platform",
    version="0.1.0",
)


@app.get("/")
def read_root() -> dict[str, str]:
    return {
        "service": "API Pulse",
        "status": "running",
        "message": "Welcome to API Pulse!",
    }


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "healthy"}


@app.post(
    "/endpoints",
    response_model=EndpointResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_endpoint(
    payload: EndpointCreate,
    db: Session = Depends(get_db),
) -> MonitoredEndpoint:
    new_endpoint = MonitoredEndpoint(
        name=payload.name,
        url=str(payload.url),
        check_interval_seconds=payload.check_interval_seconds,
        is_active=payload.is_active,
    )
    db.add(new_endpoint)
    db.commit()
    db.refresh(new_endpoint)
    return new_endpoint


@app.get("/endpoints", response_model=list[EndpointResponse])
def list_endpoints(
    is_active: bool | None = None,
    db: Session = Depends(get_db),
) -> list[MonitoredEndpoint]:
    stmt = select(MonitoredEndpoint)
    if is_active is not None:
        stmt = stmt.where(MonitoredEndpoint.is_active == is_active)
    stmt = stmt.order_by(MonitoredEndpoint.id)
    return list(db.scalars(stmt).all())


@app.get("/endpoints/{endpoint_id}", response_model=EndpointResponse)
def get_endpoint(
    endpoint_id: int,
    db: Session = Depends(get_db),
) -> MonitoredEndpoint:
    endpoint = db.get(MonitoredEndpoint, endpoint_id)
    if endpoint is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Endpoint with id {endpoint_id} not found",
        )
    return endpoint


@app.patch("/endpoints/{endpoint_id}", response_model=EndpointResponse)
def update_endpoint(
    endpoint_id: int,
    payload: EndpointUpdate,
    db: Session = Depends(get_db),
) -> MonitoredEndpoint:
    endpoint = db.get(MonitoredEndpoint, endpoint_id)
    if endpoint is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Endpoint with id {endpoint_id} not found",
        )

    updates = payload.model_dump(exclude_unset=True)
    if "url" in updates and updates["url"] is not None:
        updates["url"] = str(updates["url"])

    for field, value in updates.items():
        setattr(endpoint, field, value)

    db.commit()
    db.refresh(endpoint)
    return endpoint


@app.delete(
    "/endpoints/{endpoint_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_endpoint(
    endpoint_id: int,
    db: Session = Depends(get_db),
) -> None:
    endpoint = db.get(MonitoredEndpoint, endpoint_id)
    if endpoint is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Endpoint with id {endpoint_id} not found",
        )

    db.delete(endpoint)
    db.commit()