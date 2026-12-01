from fastapi import FastAPI

app = FastAPI(
    title="NEXORA Access Service",
    version="1.0.0"
)

@app.get("/health")
def health():
    return {
        "service": "access-service",
        "status": "healthy"
    }

@app.get("/api/v1/access/status")
def status():
    return {
        "module": "access",
        "status": "operational"
    }
