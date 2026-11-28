from datetime import datetime, timezone
# pyrefly: ignore[missing-import]
from fastapi import FastAPI, status

from app.schemas import EndpointCreate, EndpointResponse

app = FastAPI(
    title = "API Pulse",
    description= "API Monitoring and Performance Analytics Platform.",
    version= "0.1.0",
)

#temporary in-memory storage(after that replacing with postgreSql)
endpoints_db: list[dict] = []

@app.get("/")
def read_root() -> dict[str,str]:
    return {
        "service": "API Pulse",
        "status": "running",
        "message": "Welcome to API Pulse!",

    }


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status":"healthy"}


@app.post(
    "/endpoints",
    response_model=EndpointResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_endpoint(payload: EndpointCreate) -> dict:
    new_id = len(endpoints_db) + 1

    new_endpoint = {
        "id": new_id,
        "name": payload.name,
        "url": str(payload.url),
        "check_interval_seconds": payload.check_interval_seconds,
        "is_active": payload.is_active,
        "created_at": datetime.now(timezone.utc),
    }

    endpoints_db.append(new_endpoint)
    return new_endpoint

@app.get("/endpoints",response_model=list[EndpointResponse])
def list_endpoints() -> list[dict]:
    return endpoints_db