from fastapi import FastAPI

from app.api.v1.auth import router as auth_router

from app.db.database import Base, engine

from app.models.user import User


app = FastAPI(
    title="NEXORA Identity Service",
    description="Identity and authentication platform",
    version="1.0.0"
)


Base.metadata.create_all(bind=engine)


app.include_router(auth_router)


@app.get("/health")
def health():

    return {
        "service": "identity-service",
        "status": "healthy"
    }

