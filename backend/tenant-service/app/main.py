from fastapi import FastAPI

app = FastAPI(
    title="NEXORA Tenant Service",
    version="1.0.0"
)

@app.get("/health")
def health():
    return {
        "service": "tenant-service",
        "status": "healthy"
    }

@app.get("/api/v1/tenants/status")
def status():
    return {
        "module": "tenant",
        "status": "operational"
    }
