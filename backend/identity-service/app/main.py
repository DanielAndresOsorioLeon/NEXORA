from fastapi import FastAPI

app = FastAPI(
    title="NEXORA Identity Service",
    description="Authentication and authorization",
    version="1.0.0"
)

@app.get("/health", tags=["Health"])
def health():
    return {
        "service": "identity-service",
        "status": "healthy"
    }

@app.get("/api/v1/auth/status", tags=["Authentication"])
def auth_status():
    return {
        "application": "NEXORA",
        "module": "identity",
        "status": "operational"
    }
