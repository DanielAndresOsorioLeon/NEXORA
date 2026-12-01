from fastapi import FastAPI

app = FastAPI(
    title="NEXORA Residential Service",
    version="1.0.0"
)

@app.get("/health")
def health():
    return {
        "service": "residential-service",
        "status": "healthy"
    }

@app.get("/api/v1/residential/status")
def status():
    return {
        "module": "residential",
        "status": "operational"
    }
